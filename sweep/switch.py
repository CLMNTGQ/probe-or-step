"""Separate common movement and command response at the historical 60 + 20 fork."""
import argparse
from pathlib import Path

import numpy as np
from common import ARMS, FEES, FIT, GOALS, LOADS, RADII, ROOT, bank, bootstrap, save
from decision import inputs
from packet import fit as menu_fit


QUERIES = len(GOALS) * len(RADII)
INDEX = np.arange(QUERIES)
METHODS = ("mean", "translation", "response", "full")


def predict(x, y, query, arm):
    """Fit once. Only earlier families supply endpoints. A query contains a tick-60 packet."""
    if x.shape[-1] != 60 or query.shape[-1] != 60:
        raise ValueError("Packets must contain exactly three observations of 20 sensors.")
    if not all(np.isfinite(v).all() for v in (x, y, query)):
        raise ValueError("A packet or a fitting endpoint is not finite.")
    x, query = x.reshape(-1, 60).astype(float), query.reshape(-1, 60).astype(float)
    y = y.reshape(len(x), 8, 2).astype(float)
    scale = np.maximum(1e-8, x.std(0)) * np.sqrt(60)
    x, query = (x - x.mean(0)) / scale, (query - x.mean(0)) / scale

    def ridge(data):
        z = data.reshape(len(x), -1)
        w = np.linalg.solve(x.T @ x + .05 * np.eye(60), x.T @ (z - z.mean(0)))
        return (z.mean(0) + query @ w).reshape(-1, 8, 2)

    # Replace the identically zero displacement in column arm by the continuation itself.
    effects = y - y[:, arm:arm+1]
    effects[:, arm] = y[:, arm]
    fitted = ridge(effects)
    reference = fitted[:, arm:arm+1].copy()
    fitted[:, arm] = 0.
    full = fitted + reference
    np.testing.assert_allclose(full, ridge(y), rtol=0, atol=1e-8)
    mean = np.broadcast_to(y.mean(0), full.shape)
    base = mean[:, arm:arm+1]
    return dict(mean=mean, translation=reference + (mean - base),
                response=base + fitted, full=full)


def switches(prediction, a, b):
    """Return one bit per state and public query. Ties keep the primary command."""
    distances = np.linalg.norm(prediction[:, :, None, :] - GOALS, axis=-1)
    inside = (distances[..., None] <= RADII).reshape(len(prediction), 8, QUERIES)
    return ~inside[:, a, INDEX] & inside[:, b, INDEX]


def score(x, y, outcomes, fit, test, arm, validation=False):
    a, b, _ = menu_fit(x[fit], outcomes[fit])
    models = predict(x[fit], y[fit], x[test], arm)
    pred = models["full"]
    # No evaluation outcome enters the model, fitted menu or decision.
    bit = switches(pred, a, b)
    actual = outcomes[test].reshape(-1, 8, QUERIES).astype(int)
    primary, fallback = actual[:, a, INDEX], actual[:, b, INDEX]
    difference = fallback - primary
    if validation:
        return (primary + bit * difference).mean(0)

    truth = y[test].reshape(-1, 8, 2)
    real_base = truth[:, arm:arm+1]
    expected_base = pred[:, arm:arm+1]
    # Two explicitly privileged controls, each replacing one component.
    models.update(true_base=real_base + (pred - expected_base),
                  true_response=expected_base + (truth - real_base))
    keep = a != b
    assert not bit[:, ~keep].any()
    assert np.array_equal(bit, switches(models["full"], a, b))
    stats, mse = {}, {}
    alternatives = np.arange(8) != arm
    for name, pos in models.items():
        choice = switches(pos, a, b)
        stats[name] = primary + choice * difference
        stats[name + "_bit"] = choice
        err = pos - truth
        base = err[:, arm:arm+1]
        mse[name] = {
            "unchanged": (base ** 2).mean((1, 2)),
            "xy": (err ** 2).mean((1, 2)),
            "displacement": ((err[:, alternatives] - base) ** 2).mean((1, 2)),
            "menu_gap": ((err[:, b[keep]] - err[:, a[keep]]) ** 2).mean(2),
        }

    # Uniformly permuting bits within the query leaves the marginal bit rate unchanged.
    stats.update(masked=primary, shuffle=primary + difference * bit.mean(0),
                 oracle=np.maximum(primary, fallback))
    assert np.all(stats["oracle"] >= stats["full"])
    return stats, mse, keep


def collect(z):
    train = np.arange(FIT)
    test = np.arange(FIT, len(z["id"]))
    blocks, first, constant = [[] for _ in ARMS], [], []
    for l, k in np.ndindex(3, 12):
        obs, y, full = inputs(z, l, k)
        xy = z["fork_xy"][:, l][:, :, [0, k]].astype(float) * 1000.
        fixed = full.reshape(-1, 4, 8, QUERIES)
        key = fixed[train].sum((0, 1)).argmax(0)
        constant.append(fixed[test][:, :, key, INDEX].mean(1))
        arms = []
        for j, arm in enumerate(ARMS):
            args = obs[..., j, :], xy[..., j, :, :], y[:, :, :, j]
            fold = [score(*args, train[train != f], [f], arm, validation=True) for f in train]
            arms.append(np.mean(fold, 0))
            blocks[j].append(score(*args, train, test, arm))
        first.append(arms[1] - arms[0])
    return blocks, np.array(first), np.stack(constant, 1)


def by_family(x):
    return x.reshape(32, -1).mean(1)


def contrast(arr, weights):
    v = by_family(arr)
    lo, hi = np.quantile(weights @ v, [.025, .975])
    return v.mean(), lo, hi


def physically(block, arm, weights):
    for name in block[0][1]:
        for metric in block[0][1][name]:
            def values(model):
                return np.concatenate([r[1][model][metric].reshape(128, -1) for r in block], 1)
            mse = values(name)
            gain, lo, hi = contrast(values("translation") - mse, weights)
            yield dict(prefix=arm, method=name, metric=metric, n_vectors=mse.size * (
                {"xy": 8, "displacement": 7}.get(metric, 1)),
                rmse_mm=np.sqrt(mse.mean()), translation_minus_method_mm2=gain, low=lo, high=hi)


def decisions(block, arm, weights):
    # Array routing: 32 families, four equally weighted states, 36 settings, 20 queries.
    data = {k: np.stack([r[0][k] for r in block], axis=1).reshape(32, 4, 36, QUERIES)
            for k in block[0][0]}
    for name, a in data.items():
        if name.endswith("_bit"):
            continue
        gain, low, high = contrast(100 * (data["full"] - a), weights)
        delta = a - data["masked"]
        bit = data.get(name + "_bit")
        yield dict(prefix=arm, method=name, states=a.size,
                   successes=a.sum(), rate_pts=100 * a.mean(),
                   switches="" if bit is None else bit.sum(),
                   rescued="" if bit is None else (delta == 1).sum(),
                   spoiled="" if bit is None else (delta == -1).sum(),
                   full_minus_method_pts=gain, low=low, high=high)


def policy(blocks, forecast, fixed, out, weights):
    def pairs(name):
        return np.stack([[r[0][name].reshape(32, 4, QUERIES).mean(1)
                          for r in group] for group in blocks]).transpose(0, 2, 1, 3)

    d, p = pairs("full")
    md, mp = pairs("masked")
    interaction = (p - mp) - (d - md)
    np.testing.assert_array_equal(p - d, mp - md + interaction)
    fee_rows, bins = [], []
    for fee in FEES:
        net = forecast - fee
        choose = net > 0
        # Aggregate before subtracting the fee to preserve exact ties.
        observed = (p - d).mean(0) - fee
        selected = np.where(choose, p - fee, d)
        f, fl, fh = contrast(100 * (selected - d), weights)
        b, bl, bh = contrast(100 * (selected - fixed), weights)
        def wins(ref):
            return ((selected - ref).reshape(32, 36, 5, 4).mean((0, 2)) > 1e-12).sum()
        fee_rows.append(dict(fee_pts=100 * fee, queries=net.size, arcs=choose.sum(),
                             predicted_pts=100 * net.mean(), observed_pts=100 * observed.mean(),
                             mae_pts=100 * np.abs(net - observed).mean(),
                             regret_pts=100 * (np.maximum(observed, 0) - choose * observed).mean(),
                             motion_pts=100 * (mp - md).mean(), interaction_pts=100 * interaction.mean(),
                             selector_minus_forward_pts=f, forward_low=fl, forward_high=fh,
                             selector_minus_fixed_pts=b, fixed_low=bl, fixed_high=bh,
                             cells=144, wins_forward=wins(d), wins_fixed=wins(fixed)))
        for sign, label in ((-1, "negative"), (0, "zero"), (1, "positive")):
            take = np.sign(net) == sign
            bins.append(dict(fee_pts=100 * fee, sign=label, n=take.sum(),
                             predicted_pts=100 * net[take].mean() if take.any() else "",
                             observed_pts=100 * observed[take].mean() if take.any() else ""))
    save(out / "fees.csv", fee_rows)
    save(out / "calibration.csv", bins)
    cells = []
    for s, r in np.ndindex(36, 4):
        def at(x):
            return 100 * x[:, s, r::4].mean()
        cells.append(dict(load_g=LOADS[s // 12], tile=s % 12, radius_mm=RADII[r],
                          forward_pts=at(d), arc_pts=at(p), uninterrupted_pts=at(fixed),
                          masked_forward_pts=at(md), masked_arc_pts=at(mp),
                          interaction_pts=at(interaction), delta_5pts=at(p - d) - 5))
    save(out / "cells.csv", cells)


def run(out):
    blocks, forecast, fixed = collect(bank(ROOT / "bank"))
    weights = bootstrap()
    out.mkdir(exist_ok=True, parents=True)
    save(out / "physical.csv", [row for arm, block in zip(ARMS, blocks)
                                for row in physically(block, arm, weights)])
    save(out / "outcomes.csv", [row for arm, block in zip(ARMS, blocks)
                                for row in decisions(block, arm, weights)])
    policy(blocks, forecast, fixed, out, weights)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    run(parser.parse_args().out)
