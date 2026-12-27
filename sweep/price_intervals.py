"""Price sets where a packet is decisive with motion held fixed. Evaluator only."""
import argparse
from pathlib import Path

import numpy as np

from break_even import outcomes
from common import ARMS, FEES, FIT, LOADS, RADII, ROOT, bank, save
from decision import inputs
from menu import ARC, DIRECT, FIXED, MASK_P, SHUFFLE_P, collect
from opportunity import identity_value

# At most 128 states. Even analytical shuffle rates are exact at this resolution.
UNIT = 128**2
PRICES = tuple(round(100 * fee) for fee in FEES)
COMPARISONS = ("fitted", "oracle", "joint")


def units(x):
    y = np.rint(x * UNIT).astype(np.int64)
    np.testing.assert_array_equal(x, y / UNIT)
    return y


def meta(s, q):
    return dict(load_g=LOADS[s // 12], tile=s % 12, goal=q // 4, radius_mm=RADII[q % 4])


def limits(net):
    """Gross advantages in integer units. Axes: constraints, full/mask/shuffle, queries."""
    lower = np.maximum(0, net[:, 1:].max(axis=(0, 1)))
    upper = net[:, 0].min(axis=0)
    return lower, upper


def contains(lower, upper, fee_pts):
    return (100 * lower <= fee_pts * UNIT) & (fee_pts * UNIT < 100 * upper)


def interval_tables(pred, data, out):
    # At any given price the fitted prefix uses only the first three training scores.
    assert data.shape == (3, 6, 36, 20) and pred.shape == (5, 36, 20)
    assert np.isfinite(data).all() and np.isfinite(pred).all()
    np.testing.assert_array_equal(data[0, :5], data[1:, :5].mean(0))
    p = units(pred)
    d = units(data)
    free = (p[DIRECT] > p[FIXED]).astype(int)
    cutoff = p[ARC] - np.maximum(p[FIXED], p[DIRECT])
    fitted = np.where(free, d[:, DIRECT], d[:, FIXED])
    oracle = np.maximum(d[:, FIXED], d[:, DIRECT])
    gross = d[:, [ARC, MASK_P, SHUFFLE_P]]
    goals = np.broadcast_to(np.arange(20) // 4, cutoff.shape)
    records = []
    for s, q in np.ndindex(cutoff.shape):
        records.append(dict(**meta(s, q), free=free[s, q], cutoff=cutoff[s, q],
                            **{block + "_" + name: d[i, k, s, q]
                               for i, block in enumerate(("pool", "first", "second"))
                               for name, k in (("fixed", FIXED), ("forward", DIRECT),
                                               ("full", ARC), ("mask", MASK_P),
                                               ("shuffle", SHUFFLE_P))}))
    save(out / "gross.csv", records)
    summaries, grid = [], []
    for comparator in COMPARISONS:
        bases = {"fitted": [fitted], "oracle": [oracle], "joint": [fitted, oracle]}[comparator]
        rows = [dict(**meta(s, q), cutoff=cutoff[s, q]) for s, q in np.ndindex(cutoff.shape)]
        for scope, idx in [("pool", [0]), ("both", [1, 2])]:
            constraints = np.concatenate([gross[idx] - base[idx, None] for base in bases])
            lo, hi = limits(constraints)
            paid_hi = np.minimum(hi, cutoff)
            for record, (s, q) in zip(rows, np.ndindex(cutoff.shape), strict=True):
                record.update({scope + "_" + label: arr[s, q] for label, arr in
                               (("lo", lo), ("hi", hi), ("selected_hi", paid_hi))})
            for label, bound in [("all", hi), ("selected", paid_hi)]:
                width = np.maximum(0, bound - lo)
                meta_row = dict(free=comparator, scope=scope, subset=label)
                # Any fee in [0,10], inclusive. Includes the 10-point boundary itself.
                in_range = (width > 0) & (100 * lo <= max(PRICES) * UNIT)
                summaries.append(dict(**meta_row, queries=width.size, in_0_10=in_range.sum(),
                    nonempty=(width > 0).sum(),
                    tied=(bound == lo).sum(), inverted=(bound < lo).sum(),
                    goals=len(np.unique(goals[width > 0])), max_width_pts=100*width.max()/UNIT,
                    mean_width_pts=100*width.mean()/UNIT))
                for fee in PRICES:
                    keep = cutoff * 100 > fee * UNIT if label == "selected" else np.ones_like(lo, bool)
                    hit = contains(lo, bound, fee)
                    grid.append(dict(**meta_row, fee_pts=fee, queries=keep.sum(),
                                     wins=hit.sum(), goals=len(np.unique(goals[hit]))))
        save(out / (comparator + ".csv"), rows)
    save(out / "summary.csv", summaries)
    save(out / "grid.csv", grid)


def identity_tables(raw, out):
    """Separate question. Compare known tables before versus after revealing floor identity."""
    details, totals = [], []
    for j, prefix in enumerate(ARMS):
        results = []
        for l, k in np.ndindex(3, 12):
            # [family, launch, goal, radius, floor, suffix]
            hit = inputs(raw, l, k)[1][FIT:, :, :, j].transpose(0, 1, 4, 5, 2, 3)
            val = identity_value(hit)
            direct = hit.max(axis=-1).mean(axis=-1) - hit.mean(axis=-2).max(axis=-1)
            np.testing.assert_array_equal(val, direct)
            assert k != 0 or not val.any()
            results.append((val == .5).reshape(32, 2, 20))
        informative = np.stack(results, axis=2)
        counts = informative.reshape(2, 32, 36, 20).sum(axis=1)
        for s, q in np.ndindex(36, 20):
            details.append(dict(prefix=prefix, **meta(s, q), first=counts[0, s, q],
                                second=counts[1, s, q]))
        for fee in PRICES:
            both = (50 * counts > fee * 32).all(axis=0)
            pooled = 50 * counts.sum(axis=0) > fee * 64
            totals.append(dict(prefix=prefix, fee_pts=fee, comparisons=informative.size,
                               disjoint=informative.sum(), queries=pooled.size,
                               pooled=pooled.sum(), both=both.sum(),
                               goals_both=both.reshape(36, 5, 4).any((0, 2)).sum(),
                               max_pooled_pts=50 * counts.sum(axis=0).max() / 64,
                               max_weaker_block_pts=50 * counts.min(axis=0).max() / 32))
    save(out / "identity.csv", details)
    save(out / "identity_summary.csv", totals)


def run(out):
    raw = bank(ROOT / "bank")
    pred, obs = collect(raw)
    data = np.stack([obs.mean(1), outcomes(raw, FIT), outcomes(raw, FIT + 16)])
    out.mkdir(exist_ok=True, parents=True)
    interval_tables(pred, data, out)
    identity_tables(raw, out)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out", type=Path)
    run(cli.parse_args().out)
