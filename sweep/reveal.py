"""Finite four-state information values for the historical 60 + 20 menu.

This evaluator uses all potential outcomes. None of its messages are policy inputs.
The last three input axes are launch, floor, correction. Utilities count successes
out of four equally likely states. Convert to points only after aggregation.
"""

from argparse import ArgumentParser
from itertools import product
from pathlib import Path

import numpy as np

if __package__:
    from .common import ARMS, FIT, GOALS, LOADS, RADII, ROOT, TILES, bank, save
else:
    from common import ARMS, FIT, GOALS, LOADS, RADII, ROOT, TILES, bank, save

FEE_PTS = 5
POINTS = 25  # each state carries one fourth of a row's utility
LEVELS = ("none", "floor", "launch", "both", "bit")


def partitions(y):
    """Count wins for all 16 binary encoders, including complementary labels."""
    z = y.reshape(*y.shape[:-3], 4, 8)
    for labels in product((False, True), repeat=4):
        mask = np.array(labels)
        yield z[..., mask, :].sum(-2).max(-1) + z[..., ~mask, :].sum(-2).max(-1)


def partition_bound(y):
    """Enumerate all binary encoders independently of the action-pair method."""
    return np.maximum.reduce(list(partitions(y)))


def shared_bound(y):
    """Post hoc. One encoder across the two query axes (goal and radius)."""
    return np.maximum.reduce([wins.sum((-2, -1)) for wins in partitions(y)])


def shared_summary(y, scores):
    """Each context is one family, load, tile and prefix, with twenty queries."""
    wins = shared_bound(y)
    total = {k: v.sum((-2, -1)) for k, v in scores.items() if k in LEVELS}
    best_label = np.maximum(total["floor"], total["launch"])
    active = scores["gain_both"] > 0
    nq = active.sum((-2, -1))
    ng = active.any(-1).sum(-1)
    assert (total["bit"] >= wins).all() and (wins >= best_label).all()
    assert (wins[nq <= 1] == total["bit"][nq <= 1]).all()
    for p, cmd in enumerate(ARMS):
        factor = POINTS / active[p].size
        yield dict(
            prefix_command=cmd, contexts=nq[p].size, queries_per_context=y.shape[4] * y.shape[5],
            active_contexts=(nq[p] > 0).sum(), multi_query_contexts=(nq[p] > 1).sum(),
            multi_goal_contexts=(ng[p] > 1).sum(),
            contexts_losing_to_query_bit=(total["bit"][p] > wins[p]).sum(),
            best_fixed_label_gain_pts=factor * (best_label[p] - total["none"][p]).sum(),
            shared_bit_gain_pts=factor * (wins[p] - total["none"][p]).sum(),
            query_bit_gain_pts=factor * (total["bit"][p] - total["none"][p]).sum(),
        )


def counts(y):
    y = np.asarray(y)
    if y.shape[-3:] != (2, 2, 8) or y.dtype.kind not in "biuf" or not ((y == 0) | (y == 1)).all():
        raise ValueError("Binary success table with final axes (2, 2, 8) required")
    y = y.astype(bool, copy=False)
    none = y.sum((-3, -2)).max(-1)
    floor = y.sum(-3).max(-1).sum(-1)
    launch = y.sum(-2).max(-1).sum(-1)
    both = y.any(-1).sum((-2, -1))
    # Pick a pair before learning the state. An informed bit picks one member.
    first, second = np.triu_indices(8, k=1)
    bit = (y[..., first] | y[..., second]).sum((-3, -2)).max(-1)
    return dict(
        none=none, floor=floor, launch=launch, both=both, bit=bit,
        gain_floor=floor - none, gain_launch=launch - none, gain_both=both - none,
        floor_given_launch=both - launch, launch_given_floor=both - floor,
        interaction=both - floor - launch + none,
        gain_bit=bit - none, bit_over_best_label=bit - np.maximum(launch, floor),
        both_over_bit=both - bit,
    )


def success_table(raw):
    """Axes: prefix, family, load, tile, goal, radius, launch, floor, suffix."""
    np.testing.assert_array_equal(raw["id"][FIT:], np.arange(320, 352))
    xy = raw["fork_xy"][FIT:].astype(float) * 1000
    d = np.linalg.norm(xy[..., None, :] - GOALS, axis=-1)
    valid = raw["fork_up"][FIT:] >= 0.5
    b = (d[..., None] <= RADII) & valid[..., None, None]
    a = np.broadcast_to(b[:, :, :, :1], b.shape)
    return np.stack((a, b), axis=-1).transpose(4, 0, 1, 3, 6, 7, 2, 8, 5)


def verify(y, scores, saved):
    assert y.shape == (2, 32, 3, 12, 5, 4, 2, 2, 8)
    np.testing.assert_array_equal(scores["bit"], partition_bound(y))
    # The archived values are indexed by (load, tile) flattened in row-major order.
    for field, name in (("ceiling", "both"), ("unobserved", "launch")):
        old = saved[field].reshape(3, 12, 32, 2, 5, 4).transpose(3, 2, 0, 1, 4, 5)
        np.testing.assert_array_equal(4 * old, scores[name])
    a, b = y[..., 0, :], y[..., 1, :]
    disjoint = a.any(-1) & b.any(-1) & ~(a & b).any(-1)
    np.testing.assert_array_equal(scores["floor_given_launch"], disjoint.sum(-1))
    for k, v in scores.items():
        if k != "interaction":
            assert (v >= 0).all(), k
    for k in ("gain_floor", "floor_given_launch", "interaction", "bit_over_best_label", "both_over_bit"):
        assert not scores[k][:, :, :, 0].any(), k  # A/A
    assert (scores["bit"] <= scores["both"]).all()


def cells(scores):
    """Mean points over 32 independent families and five dependent goals."""
    for p, l, k, r in np.ndindex(len(ARMS), len(LOADS), len(TILES), len(RADII)):
        yield dict(
            prefix_command=ARMS[p], load_g=LOADS[l], tile=k, radius_mm=RADII[r],
            **{name + "_pts": POINTS * z[p, :, l, k, :, r].mean() for name, z in scores.items()}
        )


def summary(scores, goal_specific=False):
    for p, command in enumerate(ARMS):
        for g in range(len(GOALS)) if goal_specific else [None]:
            for name, v in scores.items():
                z = v[p] if g is None else v[p, :, :, :, g:g + 1, :]
                totals = POINTS * z.sum((0, 3))
                den = z.shape[0] * z.shape[3]
                yield dict(
                    prefix_command=command, goal="all" if g is None else g, metric=name,
                    rows=z.size, positive_rows=(z > 0).sum(), negative_rows=(z < 0).sum(),
                    families_positive=(z > 0).any((1, 2, 3, 4)).sum(),
                    mean_pts=POINTS * z.mean(), min_cell_pts=totals.min() / den,
                    max_cell_pts=totals.max() / den, cells=totals.size,
                    cells_above_fee="" if name in LEVELS or name == "interaction"
                    else (totals > FEE_PTS * den).sum(),
                )


def run(out):
    y = success_table(bank(ROOT / "bank"))
    scores = counts(y)
    with np.load(ROOT / "results/decisions.npz", allow_pickle=False) as saved:
        verify(y, scores, saved)
    out.mkdir(parents=True, exist_ok=True)
    save(out / "summary.csv", summary(scores))
    save(out / "goals.csv", summary(scores, goal_specific=True))
    save(out / "cells.csv", cells(scores))
    save(out / "shared.csv", shared_summary(y, scores))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    run(parser.parse_args().out)
