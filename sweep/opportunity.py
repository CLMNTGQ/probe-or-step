"""Re-score the exposed 60 + 20 archive without importing the historical scorer."""

from argparse import ArgumentParser
from pathlib import Path

import numpy as np

if __package__:
    from .common import ARMS, FEES, FIT, GOALS, LOADS, RADII, ROOT, TILES, bank, save
else:
    from common import ARMS, FEES, FIT, GOALS, LOADS, RADII, ROOT, TILES, bank, save


def identity_value(y):
    """Value in success units at a fixed start and prefix, given both outcome tables.

    Last axes: two equally probable worlds and eight corrections. Earlier axes
    are arbitrary. A common successful correction, or one infeasible world,
    leaves zero incremental value for revealing the world.
    """
    y = np.asarray(y)
    if y.shape[-2:] != (2, 8) or y.dtype.kind not in "biuf" or not ((y == 0) | (y == 1)).all():
        raise ValueError("Expected binary success arrays with final axes (2, 8)")
    a, b = np.moveaxis(y.astype(bool, copy=False), -2, 0)
    return 0.5 * (a.any(-1) & b.any(-1) & ~(a & b).any(-1))


def successful(xy, up):
    # Independent squared-distance implementation. Move the command axis last.
    d2 = np.square(xy.astype(float)[..., None, :] * 1000 - GOALS).sum(-1)
    won = (d2[..., None] <= np.square(RADII)) & (up[..., None, None] >= 0.5)
    return np.moveaxis(won, -3, -1)


def lookup(y, choice):
    """Wins per evaluation family from the actual suffix outcomes."""
    selected = np.broadcast_to(choice, y.shape[:-1])
    return np.take_along_axis(y, selected[..., None], axis=-1)[..., 0].sum((1, 2))


def replay(raw, saved):
    # Work in integer successes over two resets and two worlds per family.
    forks = successful(raw["fork_xy"], raw["fork_up"])
    single = successful(raw["xy"], raw["upright"])
    values, counts = [], []
    for i, (load, k) in enumerate(np.ndindex(len(LOADS), len(TILES))):
        def pair(arr):
            return arr[:, load][:, :, [0, k]]

        y = pair(forks)[FIT:]  # family, reset, world, prefix, goal, radius, suffix
        f = pair(single)
        packet = pair(raw["bit_input"]).astype(float)
        # Reconstruct the historical bit, using the fitting families only.
        centers = packet[:FIT].mean((0, 1))
        scale = np.maximum(1e-8, packet[:FIT].std((0, 1, 2)))
        score = (packet[FIT:] - centers.mean(0)) * ((centers[1] - centers[0]) / scale**2)
        bit = (score.sum(-1) > 0).astype(int)
        choices = saved["choices"][i][bit, np.arange(len(ARMS))]
        masked = saved["blind_choices"][i, 0]
        best_fixed = f[:FIT].sum((0, 1, 2)).argmax(-1)
        np.testing.assert_array_equal(best_fixed, saved["single_choice"][i])
        live, blind = lookup(y, choices), lookup(y, masked)
        fixed = lookup(f[FIT:], best_fixed)
        for name, wins in [("active", live), ("masked", blind), ("fixed", fixed)]:
            np.testing.assert_array_equal(wins, saved[name][i] * 4)
        counts.append([live, blind, fixed])
        paired = np.moveaxis(y, 2, -2)
        value = identity_value(paired)
        # Cross-check the archived max-after-observing minus max-before-observing.
        prior = saved["ceiling"][i] - saved["unobserved"][i]
        np.testing.assert_array_equal(value.mean(1), prior)
        if k == 0:
            assert not value.any()
        values.append(value)
    return np.stack(values), [np.stack(column) for column in zip(*counts)]


def opportunities(values):
    # Axes: setting, family, reset, prefix, goal, radius.
    for i, command in enumerate(ARMS):
        hit = values[:, :, :, i] > 0
        for g in [None, *range(len(GOALS))]:
            x = hit if g is None else hit[..., g:g + 1, :]
            yield dict(
                prefix_command=command, goal="all" if g is None else g, comparisons=x.size,
                disjoint=x.sum(), families=x.any((0, 2, 3, 4)).sum(),
                rows_any_reset=x.any(2).sum(), rows_both_resets=x.all(2).sum(),
                radius10=x[..., 0].sum(), radius25=x[..., 1].sum(),
                radius50=x[..., 2].sum(), radius100=x[..., 3].sum(),
                mean_value_pts=50 * x.mean(), max_cell_value_pts=50 * x.mean((1, 2, 3)).max(),
            )


def contrasts(counts, n_families):
    # Compare exact integers to avoid turning a break-even fee into a win.
    for g in ["separate", "average", *range(len(GOALS))]:
        def aggregate(x):
            if g == "average":
                return x.sum(-2)
            return x if g == "separate" else x[..., g, :]

        live, blind, fixed = map(aggregate, counts)
        n = n_families * 4 * (len(GOALS) if g == "average" else 1)
        d, p = live[:, 0], live[:, 1]
        dm, pm = blind[:, 0], blind[:, 1]
        gross, motion, ip, id_ = p - d, pm - dm, p - pm, d - dm
        np.testing.assert_array_equal(gross, motion + ip - id_)
        for cost in FEES:
            fee = round(100 * cost)
            assert fee / 100 == cost
            net = 100 * gross - fee * n
            masked = 100 * motion - fee * n
            vs_fixed = 100 * (p - fixed) - fee * n
            masked_fixed = 100 * (pm - fixed) - fee * n
            yield dict(
                goal=g, fee_pts=fee, cells=net.size,
                active_positive=(net > 0).sum(), masked_positive=(masked > 0).sum(),
                both_positive=((net > 0) & (masked > 0)).sum(),
                to_positive=((net > 0) & (masked <= 0)).sum(),
                from_positive=((net <= 0) & (masked > 0)).sum(),
                active_beats_fixed=(vs_fixed > 0).sum(),
                masked_beats_fixed=(masked_fixed > 0).sum(),
                motion_pts=100 * motion.mean() / n,
                probe_packet_pts=100 * ip.mean() / n, direct_packet_pts=100 * id_.mean() / n,
                excess_pts=100 * (ip - id_).mean() / n,
                net_pts=net.mean() / n, vs_fixed_pts=vs_fixed.mean() / n,
            )


def crossing_rows(counts, n_families):
    # Leave out one entire evaluation family at a time with the fit held fixed.
    live, blind, fixed = (arr.sum((1, -2)) for arr in counts)
    n = 4 * n_families * len(GOALS)
    for cost in FEES:
        fee = round(100 * cost)
        for i, r in np.ndindex(fixed.shape):
            a, b = live[i, :, r], blind[i, :, r]
            net = 100 * (a[1] - a[0]) - fee * n
            masked = 100 * (b[1] - b[0]) - fee * n
            if (net > 0) != (masked > 0):
                load, k = divmod(i, len(TILES))
                changes = counts[0][i, ..., r] - counts[1][i, ..., r]
                robust = []
                for raw in counts[:2]:
                    by_family = raw[i, :, :, :, r].sum(-1)
                    margin = 100 * (by_family[:, 1] - by_family[:, 0]) - fee * (4 * len(GOALS))
                    robust.append((margin.sum() - margin > 0).sum())
                yield dict(
                    fee_pts=fee, load_g=LOADS[load], tile=k, radius_mm=RADII[r],
                    active_net_pts=net/n, masked_net_pts=masked/n,
                    families_changed=changes.any((1, 2)).sum(),
                    goals_changed="|".join(map(str, np.flatnonzero(changes.any((0, 1))))),
                    positive_leave_family_out=robust[0], masked_positive_leave_family_out=robust[1],
                    probe_packet_pts=100*(a[1] - b[1])/n,
                    direct_packet_pts=100*(a[0] - b[0])/n,
                    vs_fixed_pts=100*(a[1] - fixed[i, r])/n - fee,
                )


def audit(out):
    raw = bank(ROOT / "bank")
    with np.load(ROOT / "results/decisions.npz") as f:
        saved = dict(f)
    values, counts = replay(raw, saved)
    n = len(raw["id"]) - FIT
    out.mkdir(exist_ok=True, parents=True)
    save(out / "opportunities.csv", opportunities(values))
    save(out / "contrasts.csv", contrasts([x.sum(1) for x in counts], n))
    save(out / "crossings.csv", crossing_rows(counts, n))
    print("Both prefixes, all eight suffixes and all saved per-family scores verified.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = ArgumentParser()
    parser.add_argument("out", type=Path)
    audit(parser.parse_args().out)
