"""Rescore the paired correction experiment without MuJoCo, policy files or training."""

import argparse
import csv
import hashlib
from pathlib import Path

import numpy as np
from calibration import push, walk
from window_data import COST, best, channel, decoder, joint, pick

ROOT = Path(__file__).resolve().parent
MOVES = ("direct", "wait", "positive", "negative")
OLD = [0, 2, 3]
FEES = np.array([0, 0, COST, COST])
CONDS = ("both_empty", "low_empty", "high_empty", "shared", "disjoint")


def save(folder, name, rows):
    with (folder / f"correction_{name}.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def pack(folder, dest):
    """Only invoked after fresh simulation. Archive the sufficient statistics in small parts."""
    from correction_walk import validate

    for start in range(0, 64, 16):
        rows = []
        for i in range(start, start + 16):
            with np.load(folder / f"{i:02d}.npz") as raw:
                validate(raw, i)
                row = {k: raw[k] for k in ("seed", "errors", "telemetry", "replays")}
                row["terminal_sha256"] = hashlib.sha256(
                    raw["terminal"].astype("<f8").tobytes()
                ).hexdigest()
                rows.append(row)
        np.savez_compressed(
            dest / f"correction_bank{start:02d}.npz",
            **{k: np.stack([r[k] for r in rows]) for k in rows[0]},
        )


def archive(folder):
    pieces = []
    for i in range(0, 64, 16):
        with np.load(folder / f"correction_bank{i:02d}.npz") as raw:
            pieces.append(dict(raw))
    r = {k: np.concatenate([z[k] for z in pieces]) for k in pieces[0]}
    np.testing.assert_array_equal(r["seed"], np.arange(2026122400, 2026122464))
    np.testing.assert_array_equal(np.flatnonzero(r["replays"]), [0, 31, 32, 63])
    assert r["replays"].sum() == 128
    e, log = r["errors"], r["telemetry"]
    assert e.shape == (64, 2, 4, 9, 9, 2, 3) and np.isfinite(e).all()
    assert log.shape == e.shape[:-1] + (4, 5)
    assert (log >= 0).all() and (log[..., 3:] <= log[..., 2:3] * 15).all()
    np.testing.assert_array_equal(log[..., 0] * 20, log[..., 1])
    np.testing.assert_array_equal(log[..., 0] * 4, log[..., 2])
    for a in range(4):
        for d, length in enumerate([30, 35]):
            assert (log[:, :, a, :, :, d, :, 0] == [5 if a else 0, 30, length, 25]).all()
    for i in range(0, 64, 16):
        with np.load(ROOT / f"calibration_errors{i}.npz") as raw:
            np.testing.assert_array_equal(e[i : i + 16, ..., 0, :][:, :, OLD], raw["errors"])
    return e, log


def telemetry(log):
    for split, s in [("fit", slice(32)), ("validation", slice(32, None))]:
        for d, ms in enumerate((1200, 1300)):
            for a, m in enumerate(MOVES):
                for i, phase in enumerate(["movement", "first", "second", "hold"]):
                    v = log[s, :, a, :, :, d, i, :].reshape(-1, 5)
                    yield dict(
                        split=split,
                        window_ms=ms,
                        movement=m,
                        phase=phase,
                        branches=len(v),
                        planned_ticks=v[0, 0],
                        elapsed_min_ms=v[:, 1].min(),
                        elapsed_max_ms=v[:, 1].max(),
                        motor_steps=v[:, 2].sum() * 15,
                        pwm_bound=v[:, 3].sum(),
                        torque_over_limit=v[:, 4].sum(),
                    )


def checks(e):
    return np.stack((e[..., 0] <= 0.01, e[..., 1] <= np.deg2rad(10), e[..., 2] >= 0.5), -1)


def classify(hit):
    # For each arm, compare sets of suffixes before looking at packet quality or fee.
    low, high = hit[:, 0], hit[:, 1]
    l, h = low.any(-1), high.any(-1)
    shared = (low & high).any(-1)
    return np.select([~l & ~h, ~l, ~h, shared], [0, 1, 2, 3], default=4)


def mask(x):
    return hex(int.from_bytes(np.packbits(x, bitorder="little").tobytes(), "little"))


def describe(task, grid, ms, split, hit, criteria, bit, rows, totals):
    n, _, _, plans = hit.shape
    state = classify(hit)
    for a, name in enumerate(MOVES):
        base = dict(task=task, grid=grid, window_ms=ms, split=split, movement=name)
        for i in range(n):
            info = dict(
                **base,
                row=i,
                plans=plans,
                geometry=CONDS[state[i, a]],
                low_mask=mask(hit[i, 0, a]),
                high_mask=mask(hit[i, 1, a]),
                low_count=hit[i, 0, a].sum(),
                high_count=hit[i, 1, a].sum(),
                shared_count=np.logical_and(*hit[i, :, a]).sum(),
                p1_low=bit[i, 0, a, 1],
                p1_high=bit[i, 1, a, 1],
            )
            for w, g in enumerate(("low", "high")):
                for c, k in enumerate(("position", "heading", "upright")):
                    info[g + "_" + k + "_fail"] = (
                        mask(~criteria[i, w, a, :, c]) if criteria is not None else ""
                    )
            rows.append(info)
        tally = dict(**base, n=n, **dict(zip(CONDS, np.bincount(state[:, a], minlength=5))))
        for w, g in enumerate(("low", "high")):
            for c, k in enumerate(("position", "heading", "upright")):
                tally[g + "_" + k + "_impossible"] = (
                    (~criteria[:, w, a, :, c].any(-1)).sum() if criteria is not None else ""
                )
                tally[g + "_" + k + "_failed_branches"] = (
                    (~criteria[:, w, a, :, c]).sum() if criteria is not None else ""
                )
            tally[g + "_joint_impossible"] = (~hit[:, w, a].any(-1)).sum()
        totals.append(tally)


def neighbors(fit, val):
    sd = fit["x"].std(0).clip(1e-8)
    for x, u in zip(val["x"], val["first"]):
        group = np.flatnonzero(fit["first"] == u)
        dist = np.square((fit["x"][group] - x) / sd).sum(1)
        yield group[np.argsort(dist, kind="stable")[:4]]


def decisions(hit, bit, q, estimate, arms):
    fee = FEES[arms]
    paid = fee > 0
    q = q[:, arms]
    estimate = estimate[:, arms]
    hit = hit[:, :, arms]
    bit = bit[:, :, arms]
    # Paired ceilings condition on both possible worlds and every branch outcome.
    b = q.sum(-2).max(-1) - fee
    f = q.max(-1).sum(-1) - fee
    ideal = b.copy()
    ideal[:, paid] = hit.any(-1).mean(1)[:, paid] - fee[paid]
    state = classify(hit)
    delta = 0.5 * abs(bit[:, 0, :, 1] - bit[:, 1, :, 1]) * (state == 4)
    np.testing.assert_allclose(f - b, delta, atol=2e-14)
    np.testing.assert_allclose(ideal - b, 0.5 * (state == 4) * paid, atol=2e-14)
    u, v, w = best(b), best(f), best(ideal)
    switch = ~paid[u] & paid[v]
    perfect = ~paid[u] & paid[w]
    assert (~switch | perfect).all()
    # Public pre-action choices depend only on nearest fit histories and current public history.
    blind = estimate.sum(-2)
    x = best(blind.max(-1) - fee)
    y = best(estimate.max(-1).sum(-1) - fee)
    no = pick(q.sum(-2), best(blind)) - fee
    yes = pick(q, best(estimate)).sum(-1) - fee
    access = pick(yes, y) - pick(no, x)
    sensor = pick(yes, y) - pick(no, y)
    movement = pick(no, y) - pick(no, x)
    np.testing.assert_allclose(access, sensor + movement, atol=1e-14)
    return dict(
        denied=u,
        allowed=v,
        perfect_action=w,
        switch=switch,
        perfect=perfect,
        changed=u != v,
        perfect_changed=u != w,
        blind=paid[u],
        refuse=~paid[v],
        denied_net=pick(b, u),
        allowed_net=pick(f, v),
        perfect_net=pick(ideal, w),
        access=pick(f, v) - pick(b, u),
        perfect_access=pick(ideal, w) - pick(b, u),
        within_action=pick(f, v) - pick(b, v),
        reselection=pick(b, v) - pick(b, u),
        disjoint=(state[:, paid] == 4).any(-1),
        shared=(state[:, paid] == 3).any(-1),
        both_feasible=(state[:, paid] >= 3).any(-1),
        unreachable=~hit.any((1, 2, 3)),
        local_denied=x,
        local_allowed=y,
        local_switch=~paid[x] & paid[y],
        local_changed=x != y,
        local_net=pick(yes, y),
        local_denied_net=pick(no, x),
        local_access=access,
        local_sensor=sensor,
        local_motion=movement,
    )


def verify_original(task, grid, values):
    with (ROOT / "calibration_rows.csv").open() as f:
        ref = [r for r in csv.DictReader(f) if r["task"] == task and r["grid"] == grid]
    for k in values.keys() & ref[0].keys():
        np.testing.assert_allclose(values[k], [float(r[k]) for r in ref], atol=1e-12, rtol=0)


def run(bank, out):
    errors, log = archive(bank)
    save(out, "timing", list(telemetry(log)))
    masks, geometry, rows, summary, changes = [], [], [], [], []
    for task in ("walk", "push"):
        for grid, k in [("base", 4), ("fine", 9)]:
            fit, val = [
                walk(ROOT, s, k == 9) if task == "walk" else push(s, k == 9) for s in (True, False)
            ]
            bits = [
                channel(z["z"], decoder(fit["z"]), task)[:, 0][:, :, [0, 0, 1, 2]]
                for z in (fit, val)
            ]
            near = np.stack(list(neighbors(fit, val)))
            for d, ms in enumerate((1200, 1300) if task == "walk" else ("rest",)):
                groups = []
                for idx, (data, part, split) in enumerate(
                    [(fit, slice(32), "fit"), (val, slice(32, None), "validation")]
                ):
                    if task == "walk":
                        c = checks(errors[part, :, :, :k, :k, d]).reshape(32, 2, 4, k * k, 3)
                        h = c.all(-1)
                    else:
                        c = None
                        h = data["hit"][:, :2][:, :, [0, 0, 1, 2]]
                    if d == 0:
                        np.testing.assert_array_equal(h[:, :, OLD], data["hit"][:, :2])
                    describe(task, grid, ms, split, h, c, bits[idx], masks, geometry)
                    groups.append(joint(h, bits[idx]))
                qfit, q = groups
                pred = qfit[near].mean(1)
                for menu, arms in [("original", OLD), ("wait", [0, 1, 2, 3])]:
                    meta = dict(task=task, grid=grid, window_ms=ms, menu=menu)
                    v = decisions(h, bits[1], q, pred, arms)
                    if menu == "original" and d == 0:
                        verify_original(task, grid, v)
                    labels = np.array(MOVES)[arms]
                    action_cols = (
                        "denied",
                        "allowed",
                        "perfect_action",
                        "local_denied",
                        "local_allowed",
                    )
                    for i in range(len(h)):
                        rows.append(
                            dict(
                                **meta,
                                row=i,
                                **{
                                    name: labels[val[i]]
                                    if name in action_cols
                                    else int(val[i])
                                    if val.dtype == bool
                                    else val[i]
                                    for name, val in v.items()
                                },
                            )
                        )
                    stats = dict(**meta, n=len(h))
                    for key, x in v.items():
                        if key in action_cols:
                            continue
                        if x.dtype == bool:
                            stats[key] = x.sum()
                        else:
                            stats[key] = x.mean()
                            stats[key + "_se"] = x.std(ddof=1) / np.sqrt(len(x))
                    summary.append(stats)
                    if menu == "wait" and task == "walk":
                        if not d:
                            base = v
                        else:
                            for key, x in v.items():
                                diff = x.astype(float) - base[key].astype(float)
                                if key in action_cols:
                                    continue
                                changes.append(
                                    dict(
                                        grid=grid,
                                        metric=key,
                                        n=len(h),
                                        increased=(diff > 1e-12).sum(),
                                        decreased=(diff < -1e-12).sum(),
                                        mean_delta=diff.mean(),
                                        paired_se=diff.std(ddof=1) / np.sqrt(len(diff)),
                                    )
                                )
                    print(
                        task,
                        grid,
                        ms,
                        menu,
                        {
                            k: round(float(stats[k]), 6)
                            for k in (
                                "switch",
                                "perfect",
                                "changed",
                                "access",
                                "disjoint",
                                "shared",
                                "unreachable",
                                "local_access",
                            )
                        },
                    )
    for key, v in [
        ("masks", masks),
        ("geometry", geometry),
        ("rows", rows),
        ("summary", summary),
        ("changes", changes),
    ]:
        save(out, key, v)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    p = argparse.ArgumentParser()
    p.add_argument(
        "--rows", type=Path, help="Pack raw simulation files into the output directory first"
    )
    p.add_argument("--bank", type=Path, default=ROOT)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    if args.rows:
        pack(args.rows, args.out)
    run(args.out if args.rows else args.bank, args.out)
