"""One fixed fallback correction. Historical decisions only. No neural or simulator calls."""
import argparse
from pathlib import Path
import numpy as np
from common import ARMS, FEES, FIT, ROOT, bank, bootstrap, save
from decision import inputs, estimate, evaluate


def fit(x, y):
    """Fit on other families only. x [family,launch,floor,60], y [...,8,5,4]."""
    states = x.reshape(-1, 60).astype(float)
    if not np.isfinite(states).all():
        raise ValueError("Non-finite training history")
    mu, sd = states.mean(0), np.maximum(states.std(0), 1e-8)
    library = (states - mu) / sd
    outcomes = y.reshape(-1, 8, 20).astype(int)
    primary = outcomes.sum(0).argmax(0)
    k = np.arange(20)
    added = (outcomes * (1 - outcomes[:, primary, k])[:, None]).sum(0)
    fallback = np.where(added.max(0) > 0, added.argmax(0), primary)
    delta = outcomes[:, fallback, k] - outcomes[:, primary, k]

    def predict(packet):
        if packet.shape[-1] != 60 or not np.isfinite(packet).all():
            raise ValueError("Use finite observations through tick 60")
        q = (packet.reshape(-1, 60).astype(float) - mu) / sd
        distance = np.sum((q[:, None] - library[None]) ** 2, axis=-1)
        ties = distance == distance.min(1, keepdims=True)
        return (ties.astype(int) @ delta) > 0

    return primary, fallback, predict


def score_one(train, test, x, y):
    a, b, fn = fit(x[train], y[train])
    bit = fn(x[test])
    k = np.arange(20)
    table = y[test].reshape(-1, 8, 20).astype(float)
    m, alt = table[:, a, k], table[:, b, k]
    gain = alt - m
    # Conditional mean over all within-context bit permutations. Evaluation only.
    expected = m + bit.mean(0) * gain
    rows = dict(active=m + bit * gain, masked=m, shuffle=expected, oracle=np.maximum(m, alt),
                switch=bit, improve=bit & (gain > 0), harm=bit & (gain < 0))
    return {key: val.reshape(-1, 4, 20).mean(1) for key, val in rows.items()}


def evaluate_grid(z):
    scores, forecast, fixed = [], [], []
    train, test = np.arange(FIT), np.arange(FIT, 48)
    for l, k in np.ndindex(3, 12):
        obs, y, full = inputs(z, l, k)
        old = evaluate(obs[test], y[test], full[test], estimate(obs[train], y[train], full[train]))
        fixed.append(old["fixed"].reshape(32, 20))
        fold, blocks = [], []
        for j in range(2):
            xj, yj = obs[..., j, :], y[:, :, :, j]
            fold.append(np.stack([score_one(train[train != f], [f], xj, yj)["active"][0]
                                  for f in train]).mean(0))
            result = score_one(train, test, xj, yj)
            result["historical"] = old["active"][:, j].reshape(32, 20)
            np.testing.assert_array_equal(result["masked"], old["masked"][:, j].reshape(32, 20))
            np.testing.assert_allclose(result["active"] - result["masked"],
                                       result["improve"] - result["harm"])
            assert np.all(result["oracle"] >= result["active"])
            blocks.append(result)
        forecast.append(fold[1] - fold[0])
        scores.append(blocks)
    # prefix, family, public setting, goal, radius
    return ({key: np.stack([[s[j][key] for s in scores] for j in range(2)])
             .transpose(0, 2, 1, 3).reshape(2, 32, 36, 5, 4)
             for key in scores[0][0]}, np.stack(forecast).reshape(36, 5, 4),
            np.stack(fixed, 1).reshape(32, 36, 5, 4))


def interval(x):
    means = x.reshape(32, -1).mean(1) * 100.
    return np.quantile(bootstrap() @ means, [.025, .975])


def summarize(scores, forecast, fixed, out):
    out.mkdir(parents=True, exist_ok=True)
    stats, policy, calibration = [], [], []
    for j, prefix in enumerate(ARMS):
        for key, block in scores.items():
            current = block[j]
            diff = (scores["active"][j] - current if key in
                    ("masked", "shuffle", "historical", "oracle") else None)
            low, high = interval(diff) if diff is not None else ("", "")
            stats.append(dict(prefix=prefix, metric=key, percentage=100 * current.mean(),
                              n_states=4 * current.size,
                              count="" if key == "shuffle" else int(round(4 * current.sum())),
                              active_minus_metric_pts="" if diff is None else 100 * diff.mean(),
                              low=low, high=high))
    d, p = scores["active"]
    for fee in FEES:
        pred = forecast - fee
        choose = pred > 0
        delta = p - d - fee
        observed = delta.mean(0)
        selected = np.where(choose, p - fee, d)
        improvement = selected - d
        gap = selected - fixed
        low, high = interval(improvement)
        low_b, high_b = interval(gap)
        policy.append(dict(fee_pts=100 * fee, queries=pred.size, choose_arc=choose.sum(),
                           predicted_delta_pts=100 * pred.mean(), actual_delta_pts=100 * observed.mean(),
                           mae_pts=100 * np.abs(pred - observed).mean(),
                           regret_pts=100 * (np.maximum(observed, 0.) - choose * observed).mean(),
                           selector_minus_forward_pts=100 * improvement.mean(),
                           forward_low=low, forward_high=high,
                           selector_minus_fixed_pts=100 * gap.mean(), fixed_low=low_b, fixed_high=high_b,
                           cells=144, cells_beating_forward=(improvement.mean((0, 2)) > 0).sum(),
                           cells_beating_fixed=(gap.mean((0, 2)) > 0).sum()))
        for sign, label in ((-1, "negative"), (0, "zero"), (1, "positive")):
            take = np.sign(pred) == sign
            calibration.append(dict(fee_pts=100 * fee, predicted_sign=label, queries=take.sum(),
                                    predicted_delta_pts=100 * pred[take].mean() if take.any() else "",
                                    actual_delta_pts=100 * observed[take].mean() if take.any() else ""))
    save(out / "packet.csv", stats)
    save(out / "selector.csv", policy)
    save(out / "calibration.csv", calibration)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    summarize(*evaluate_grid(bank(ROOT / "bank")), ap.parse_args().out)
