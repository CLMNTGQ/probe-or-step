"""Fit-only estimate of net gain. No validation observation enters the pre-action table."""

import argparse
from fractions import Fraction
from pathlib import Path

import numpy as np
from common import ARMS, FEES, FIT, GOALS, LOADS, RADII, TILES, bank, key, lower, save

BINS = np.array([-2.0, -0.10, -0.05, 0.0, 0.05, 0.10, 2.0])


def exact(out):
    rows = []
    for i in range(1, 10):
        p = Fraction(i, 10)
        for q in map(Fraction, ["0.5", "0.6", "0.75", "0.9", "1"]):
            direct = max(1 - p, p)
            # Sum the maximum joint mass over the two observations, independently of the formula.
            informed = max((1 - p) * q, p * (1 - q)) + max((1 - p) * (1 - q), p * q)
            assert informed == max(direct, q)
            for fee in FEES:
                cost = Fraction(str(fee))
                forecast = max(0, q - direct) - cost
                observed = informed - direct - cost
                regret = max(0, observed) - int(forecast > 0) * observed
                assert forecast == observed and regret == 0
                rows.append(
                    dict(
                        prior=float(p),
                        accuracy=float(q),
                        fee=fee,
                        information=float(informed - direct),
                        predicted_delta=float(forecast),
                        delta=float(observed),
                        choose_probe=int(forecast > 0),
                        regret=float(regret),
                    )
                )
    save(out / "exact.csv", rows)


def inputs(z, l, k):
    def get(name):
        return z[name][:, l][:, :, [0, k]].astype(float)

    obs = get("bit_input")
    shape = obs.shape[:4]

    def success(start, align):
        d = np.linalg.norm(1000 * get(start)[..., None, :] - GOALS, axis=-1)
        return (d[..., None] <= RADII) & (get(align)[..., None, None] >= 0.5)

    y = success("fork_xy", "fork_up")
    fixed = success("xy", "upright")
    assert y.shape == shape + (8, 5, 4) and fixed.shape == shape[:3] + (8, 5, 4)
    for i, a in enumerate(ARMS):
        np.testing.assert_array_equal(y[:, :, :, i, a], fixed[:, :, :, a])
    return obs, y, fixed


def decoder(x):
    means = x.mean((0, 1))
    w = (means[1] - means[0]) / np.maximum(x.std((0, 1, 2)), 1e-8) ** 2
    return means.mean(0), w


def apply(x, parameters):
    center, w = parameters
    return ((x - center) * w).sum(-1) > 0


def optimal(y, b):
    # Score the joint (bit,success) mass on the fitting starts. Empty events choose index 0.
    return np.stack(
        [(y * (b == v)[..., None, None, None]).sum((0, 1, 2)).argmax(-3) for v in (0, 1)]
    )


def run(y, b, policy):
    chosen = np.where(b[..., None, None], policy[1], policy[0])
    return np.take_along_axis(y, chosen[..., None, :, :], axis=-3).squeeze(-3).mean((1, 2))


def estimate(obs, y, fixed):
    dec = decoder(obs)
    bit = apply(obs, dec)
    blank = np.zeros_like(bit)
    truth = np.broadcast_to(np.array([False, True])[None, None, :, None], bit.shape)
    m = optimal(y, bit)
    prior = optimal(y, blank)
    oracle = optimal(y, truth)
    single = fixed.sum((0, 1, 2)).argmax(-3)
    pred = run(y, bit, m).mean(0)
    return dict(dec=dec, m=m, prior=prior, oracle=oracle, single=single, pred=pred)


def evaluate(obs, y, fixed, r):
    bit = apply(obs, r["dec"])
    blank = np.zeros_like(bit)
    truth = np.broadcast_to(np.array([False, True])[None, None, :, None], bit.shape)
    actual = run(y, bit, r["m"])
    blind = run(y, blank, r["prior"])
    perfect = run(y, truth, r["oracle"])
    single = (
        np.take_along_axis(fixed, r["single"][None, None, None, None, :, :], axis=3)
        .squeeze(3)
        .mean((1, 2))
    )
    # Paired oracle knows both possible outcomes, still limited to one command after the prefix.
    ceiling = y.max(4).mean((1, 2))
    without = y.mean(2).max(3).mean(1)
    assert (ceiling >= without).all() and (ceiling >= actual).all()
    return dict(
        active=actual,
        masked=blind,
        known=perfect,
        fixed=single,
        ceiling=ceiling,
        unobserved=without,
        accuracy=(bit == truth).mean((1, 2)),
    )


def score(data, out):
    exact(out)
    records = []
    contexts = []
    for l, k in np.ndindex(len(LOADS), len(TILES)):
        arrays = inputs(data, l, k)
        plan = estimate(*(item[:FIT] for item in arrays))
        values = evaluate(*(item[FIT:] for item in arrays), plan)
        d, p = values["active"].transpose(1, 0, 2, 3)
        dm, pm = values["masked"].transpose(1, 0, 2, 3)
        direct, probe = plan["pred"]
        if k == 0:
            np.testing.assert_array_equal(values["accuracy"], np.full((32, 2), 0.5))
            np.testing.assert_array_equal(values["active"], values["masked"])
        hit = data["hit"][FIT:, l][:, :, [0, k]][..., list(ARMS)]
        records.append(
            dict(
                **values,
                contact=(hit <= 60).mean((0, 1, 2)),
                pred=plan["pred"],
                choices=plan["m"],
                blind_choices=plan["prior"],
                perfect_choices=plan["oracle"],
                single_choice=plan["single"],
            )
        )
        for g, t in np.ndindex(5, 4):

            def value(arm, i):
                return values[arm][:, i, g, t].mean()

            contexts.append(
                dict(
                    **key(l, k),
                    goal=g,
                    radius_mm=RADII[t],
                    predicted_gross=(probe - direct)[g, t],
                    observed_gross=(p - d)[:, g, t].mean(),
                    I_probe=(p - pm)[:, g, t].mean(),
                    I_direct=(d - dm)[:, g, t].mean(),
                    I_excess=((p - pm) - (d - dm))[:, g, t].mean(),
                    direct=value("active", 0),
                    probe=value("active", 1),
                    masked_direct=value("masked", 0),
                    masked_probe=value("masked", 1),
                    perfect_direct=value("known", 0),
                    perfect_probe=value("known", 1),
                    fixed=values["fixed"][:, g, t].mean(),
                    paired_ceiling_direct=value("ceiling", 0),
                    paired_ceiling_probe=value("ceiling", 1),
                    tile_value_direct=value("ceiling", 0) - value("unobserved", 0),
                    tile_value_probe=value("ceiling", 1) - value("unobserved", 1),
                )
            )
    save(out / "contexts.csv", contexts)
    archive = {name: np.stack([r[name] for r in records]) for name in records[0]}
    np.savez_compressed(out / "decisions.npz", **archive)
    return aggregate(archive, out)


def aggregate(a, out):
    # cell x family x goal x tolerance, then means over the same five goals in every cell.
    d, p = a["active"].transpose(2, 0, 1, 3, 4)
    dm, pm = a["masked"].transpose(2, 0, 1, 3, 4)
    pred = a["pred"][:, 1] - a["pred"][:, 0]
    gross = p - d
    ip = p - pm
    idirect = d - dm
    effects = {
        "gross": gross,
        "I_excess": ip - idirect,
        "I_probe": ip,
        "I_direct": idirect,
        "vs_fixed": p - a["fixed"],
    }
    av = {name: v.mean((1, 2)) for name, v in effects.items()}
    lb = {name: lower(v.mean(2).swapaxes(0, 1)) for name, v in effects.items()}
    # A constant cost cancels from the bootstrap deviations. Reuse the same bounds for all prices.
    rows = []
    bins = []
    summary = []
    for c in FEES:
        hat = pred - c
        true = gross.mean(1) - c
        selected = hat > 0
        regret = true.clip(min=0) - selected * true
        calibrated = hat - true
        assert np.all(regret >= 0) and np.all(regret <= abs(calibrated) + 1e-12)
        value = d.mean(1) + selected * true
        fi = np.digitize(hat, BINS[1:-1])
        ece = 0.0
        for j in range(len(BINS) - 1):
            subset = fi == j
            n = int(subset.sum())
            delta = calibrated[subset].mean() if n else ""
            if n:
                ece += abs(delta) * n / hat.size
            bins.append(
                dict(
                    fee=c,
                    lo=BINS[j],
                    hi=BINS[j + 1],
                    n=n,
                    predicted=hat[subset].mean() if n else "",
                    observed=true[subset].mean() if n else "",
                    prediction_minus_observation=delta,
                )
            )
        summary.append(
            dict(
                fee=c,
                contexts=hat.size,
                hat_delta=hat.mean(),
                delta=true.mean(),
                bias=calibrated.mean(),
                mae=abs(calibrated).mean(),
                binned_error=ece,
                regret=regret.mean(),
                select=selected.mean(),
                direct=d.mean(),
                probe=p.mean() - c,
                selector=value.mean(),
                fixed=a["fixed"].mean(),
                I_probe=ip.mean(),
                I_direct=idirect.mean(),
                I_excess=(ip - idirect).mean(),
            )
        )
        for i, t in np.ndindex(len(TILES) * len(LOADS), 4):
            l, k = divmod(i, len(TILES))
            rows.append(
                dict(
                    **key(l, k),
                    radius_mm=RADII[t],
                    fee=c,
                    break_even=av["gross"][i, t],
                    hat_delta=hat[i, :, t].mean(),
                    delta=true[i, :, t].mean(),
                    delta_lower=lb["gross"][i, t] - c,
                    I_probe=av["I_probe"][i, t],
                    I_probe_lower=lb["I_probe"][i, t],
                    I_direct=av["I_direct"][i, t],
                    I_excess=av["I_excess"][i, t],
                    I_lower=lb["I_excess"][i, t],
                    vs_fixed=av["vs_fixed"][i, t] - c,
                    vs_fixed_lower=lb["vs_fixed"][i, t] - c,
                    mae=abs(calibrated[i, :, t]).mean(),
                    regret=regret[i, :, t].mean(),
                    direct=d[i, :, :, t].mean(),
                    probe=p[i, :, :, t].mean() - c,
                    accuracy_direct=a["accuracy"][i, :, 0].mean(),
                    accuracy_probe=a["accuracy"][i, :, 1].mean(),
                    fixed=a["fixed"][i, :, :, t].mean(),
                    selector=value[i, :, t].mean(),
                    perfect_probe=a["known"][i, :, 1, :, t].mean() - c,
                    perfect_direct=a["known"][i, :, 0, :, t].mean(),
                    paired_probe_ceiling=a["ceiling"][i, :, 1, :, t].mean() - c,
                    contact_direct=a["contact"][i, 0],
                    contact_probe=a["contact"][i, 1],
                )
            )
    save(out / "frontier.csv", rows)
    save(out / "reliability.csv", bins)
    save(out / "summary.csv", summary)
    print("All contexts and costs", len(rows), len(bins))
    for x in summary:
        print(x)
    return rows


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    arg = argparse.ArgumentParser()
    arg.add_argument("bank", type=Path)
    arg.add_argument("out", type=Path)
    a = arg.parse_args()
    a.out.mkdir(exist_ok=True, parents=True)
    score(bank(a.bank), a.out)
