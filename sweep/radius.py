"""Exact radius intervals for paired, fixed-prefix corrections on exposed L0 data."""

from argparse import ArgumentParser
from pathlib import Path

import numpy as np

if __package__:
    from .common import ARMS, FIT, GOALS, LOADS, RADII, ROOT, bank, save
else:
    from common import ARMS, FIT, GOALS, LOADS, RADII, ROOT, bank, save

EPS = (0, 0.5, 1, 5)  # mm


def bounds(errors):
    """Last three axes are reset, world and correction. Return two lower bounds and one upper."""
    e = np.asarray(errors, float)
    if e.shape[-3:] != (2, 2, 8) or np.isnan(e).any() or (e < 0).any():
        raise ValueError("Expected nonnegative errors with final axes (2, 2, 8)")
    lower = e.min(-1).max((-2, -1))       # Any suffix per draw and world.
    consistent = e.max(-3).min(-1).max(-1)  # One suffix per world across draws.
    upper = e.max(-2).min((-2, -1))       # A common suffix on either draw ends disjointness.
    return lower, consistent, upper


def inside(lo, hi, radius, eps=0):
    """Every radius in the closed perturbation band must belong to [lo, hi)."""
    return (lo <= radius - eps) & (radius + eps < hi)


def peak(lo, hi):
    """Maximum number of nonempty intervals containing the same finite radius."""
    valid = lo < hi
    starts, ends = np.sort(lo[valid]), np.sort(hi[valid])
    # At tied endpoints, exclude all intervals ending at the new start.
    return int((np.arange(1, starts.size + 1) - np.searchsorted(ends, starts, side="right")).max(initial=0))


def raw_errors(raw):
    """Return mm in prefix, goal, family, load, tile, draw, world, suffix order."""
    np.testing.assert_array_equal(raw["id"][FIT:], np.arange(320, 352))
    xy = raw["fork_xy"][FIT:].astype(float) * 1000
    dist = np.linalg.norm(xy[..., None, :] - GOALS, axis=-1)
    dist[raw["fork_up"][FIT:] < 0.5] = np.inf
    a = np.broadcast_to(dist[:, :, :, :1], dist.shape)
    return np.stack((a, dist), axis=-2).transpose(4, 7, 0, 1, 3, 2, 6, 5)


def verify_sets(e):
    """Independently enumerate all breakpoints and discrete perturbation bands."""
    e = e.reshape(-1, 2, 2, 8)
    lo, same, hi = (a[:, None] for a in bounds(e))
    cut = e.reshape(len(e), -1)
    cut = np.where(np.isfinite(cut), cut, 0)
    fixed = np.broadcast_to(RADII, (len(e), len(RADII)))
    for eps in EPS:
        r = np.c_[fixed, cut, np.zeros(len(e))] if not eps else fixed
        passed = e[:, None] <= (r - eps)[..., None, None, None]
        possible = e[:, None] <= (r + eps)[..., None, None, None]
        shared = possible.all(3).any((2, 3))
        repeat = passed.any(-1).all((2, 3)) & ~shared
        persist = passed.all(2).any(-1).all(-1) & ~shared
        np.testing.assert_array_equal(inside(lo, hi, r, eps), repeat)
        np.testing.assert_array_equal(inside(same, hi, r, eps), persist)


def analyse(errors):
    discrete, intervals, cases = [], [], []
    for arm, command in enumerate(ARMS):
        all_e = errors[arm]
        verify_sets(all_e)
        # World A paired with itself must never generate an opportunity.
        lower, _, upper = bounds(all_e[..., 0, :, :, :])
        assert not (lower < upper).any()
        for g in ["all", *range(len(GOALS))]:
            e = all_e if g == "all" else all_e[g]
            lo, same, hi = bounds(e)
            assert (lo <= same).all()
            ids = dict(prefix_command=command, goal=g, rows=lo.size)
            for name, left in [("repeat", lo), ("persistent", same)]:
                valid = left < hi
                original = inside(left[..., None], hi[..., None], np.asarray(RADII)).any(-1)
                intervals.append(dict(
                    **ids, criterion=name, any_finite=valid.sum(),
                    within_10_to_100=(valid & (left <= 100) & (hi > 10)).sum(),
                    any_original=original.sum(), max_simultaneous=peak(left, hi),
                ))
            for r in RADII:
                good = e <= r
                hit = good.any(-1).all(-1) & ~good.all(-2).any(-1)
                both = hit.all(-1)
                np.testing.assert_array_equal(both, inside(lo, hi, r))
                if g == "all":
                    for goal, f, load, k in np.argwhere(both):
                        ix = (goal, f, load, k)
                        common = good[ix].all(0)
                        cases.append(dict(
                            prefix_command=command, family=320 + f, load_g=LOADS[load],
                            tile=k, goal=goal, radius_mm=r,
                            repeat_lower_mm=lo[ix], persistent_lower_mm=same[ix],
                            upper_exclusive_mm=hi[ix],
                            repeat_clearance_mm=min(r - lo[ix], hi[ix] - r),
                            persistent_clearance_mm=min(r - same[ix], hi[ix] - r),
                            shared_A="|".join(map(str, np.flatnonzero(common[0]))),
                            shared_B="|".join(map(str, np.flatnonzero(common[1]))),
                        ))
                row = dict(**ids, radius_mm=r, draw_hits=hit.sum(), either_draw=hit.any(-1).sum())
                for eps, tag in zip(EPS, ["0", "0p5", "1", "5"], strict=True):
                    row["repeat_" + tag] = inside(lo, hi, r, eps).sum()
                    row["persistent_" + tag] = inside(same, hi, r, eps).sum()
                discrete.append(row)
    return intervals, discrete, cases


def run(out):
    errors = raw_errors(bank(ROOT / "bank"))
    assert errors.shape == (2, 5, 32, 3, 12, 2, 2, 8)
    intervals, discrete, cases = analyse(errors)
    old = np.genfromtxt(ROOT / "boundary/opportunities.csv", names=True, dtype=None,
                        delimiter=",", encoding="utf-8")
    for record in old:
        rows = [r for r in discrete if r["prefix_command"] == record["prefix_command"]
                and str(r["goal"]) == record["goal"]]
        for field, column in [("draw_hits", "disjoint"), ("either_draw", "rows_any_reset"),
                              ("repeat_0", "rows_both_resets")]:
            assert sum(r[field] for r in rows) == record[column]
    out.mkdir(exist_ok=True, parents=True)
    save(out / "intervals.csv", intervals)
    save(out / "radii.csv", discrete)
    save(out / "repeats.csv", cases)
    print("All breakpoints, registered radii, perturbation bands and prior counts agree.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = ArgumentParser()
    parser.add_argument("out", type=Path)
    run(parser.parse_args().out)
