"""Reconstruct the initial-choice ceiling independently of the historical decoders."""
import argparse
import csv
from pathlib import Path

import numpy as np

from common import ARMS, FEES, FIT, GOALS, LOADS, RADII, ROOT, TILES, bank, save


def counts(z):
    """Integer successes per public query over 32 families x 2 starts x 2 tile slots."""
    records = {}
    for li, load in enumerate(LOADS):
        for tile in range(len(TILES)):
            def success(name, up):
                xy = z[name][:, li][:, :, [0, tile]].astype(float) * 1000
                ok = z[up][:, li][:, :, [0, tile]] >= .5
                dist = ((xy[..., None, :] - GOALS)**2).sum(-1)
                return ok[..., None, None] & (dist[..., None] <= np.square(RADII))

            y = success("fork_xy", "fork_up")
            full = success("xy", "upright")
            for j, a in enumerate(ARMS):
                np.testing.assert_array_equal(y[..., j, a, :, :], full[..., a, :, :])
            # Choose the fixed command and the masked correction on fitting states only.
            def fitted(data):
                train = data[:FIT].sum((0, 1, 2))
                held = data[FIT:].sum((0, 1, 2))
                return np.take_along_axis(held, train.argmax(0)[None], axis=0)[0]

            fixed = fitted(full)
            masked = fitted(y[:, :, :, 1])
            # The suffix, unlike the prefix, is chosen with full knowledge of each outcome.
            direct, probe = y[FIT:].any(axis=4).sum((0, 1, 2))
            for g, j in np.ndindex(len(GOALS), len(RADII)):
                records[load, tile, g, RADII[j]] = [int(a[g, j]) for a in
                                                      (direct, probe, fixed, masked)]
    return records


def verify(records, path):
    with path.open() as stream:
        rows = list(csv.DictReader(stream))
    data = {}
    for r in rows:
        key = tuple(float(r[k]) for k in ("load_g", "tile", "goal", "radius_mm"))
        data[key] = [128 * float(r[k]) for k in
                     ("paired_ceiling_direct", "paired_ceiling_probe", "fixed", "masked_probe")]
    if len(rows) != len(data) or len(data) != 720 or data != records:
        raise ValueError("The branch reconstruction differs from the original 720 contexts")


def report(records):
    # Units of 1/128 of one point avoid floating point errors at fee ties.
    for cost in FEES:
        fee = round(cost * 100)
        for goal in ["all", *range(len(GOALS))]:
            rows = [v for k, v in records.items() if goal == "all" or k[2] == goal]
            d, p, fixed, masked = np.array(rows).T * 100
            p, masked = p - 128 * fee, masked - 128 * fee
            best = np.maximum(d, p)
            free = np.maximum(d, fixed)
            if np.any(masked > p):
                raise ValueError("Masked correction exceeds the oracle")
            def points(x):
                return x.mean() / 128
            yield dict(fee_pts=fee, goal=goal, queries=len(rows),
                       fixed_pts=points(fixed), best_two_pts=points(best),
                       two_minus_fixed_pts=points(best-fixed),
                       best_two_wins=(best > fixed).sum(), best_two_ties=(best == fixed).sum(),
                       probe_wins=(p > free).sum(), masked_probe_wins=(masked > free).sum(),
                       new_wins=((p > free) & (masked <= free)).sum(),
                       oracle_margin_pts=points((p-free).clip(min=0)),
                       masked_margin_pts=points((masked-free).clip(min=0)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    archive = counts(bank(ROOT / "bank"))
    verify(archive, ROOT / "results/contexts.csv")
    save(parser.parse_args().out, report(archive))
