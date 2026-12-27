"""Offline diagnostic only. Never pass the engineering packs to a decision policy."""
import argparse
import csv
import hashlib
import json
from itertools import product
from pathlib import Path

import numpy as np

if __package__:
    from .decision_boundary import DIRECT, HOLD, PROBE, WAIT, schedule
else:
    from decision_boundary import DIRECT, HOLD, PROBE, WAIT, schedule

ROOT = Path(__file__).resolve().parent
GOALS = ((0, 0), (100, 0), (180, -70), (180, 70), (250, 0))
RADII = (10, 25, 50, 100)
PREFIX = {"direct": DIRECT, "pivot": PROBE, "wait": WAIT}
SURFACES = ("rigid", "fast", "slow")
COMMAND = dict(enumerate(((.2, 0, 0), (.25, 0, .65), (.28, 0, -.75), (.28, 0, .75),
                          (.24, 0, -.5), (0, 0, 1), (.3, 0, 0), (.23, 0, 1.2))))
COMMAND[HOLD] = (0, 0, 0)
# Pin complete manifests, including controller, assets, reset and trace digests.
PACKS = ("7d60165ba274ad41a1f9214177229ac1cf8961e74cd02b98225fb58b22ffb685",
         "3f355ee339cb51a4634df63e078b4824bac426d03ae7ae0e64d9487e2b5d8e4a")
LABELS = "97a51c929c7015dc16ec9f666ccd98f29a16827a535c2a34f927bd0cfeacbf05"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def verify(path, expected):
    require(hashlib.sha256(path.read_bytes()).hexdigest() == expected, f"Unexpected file {path}")


def score(success):
    """Two steps × two equiprobable supports × eight suffixes. Return points."""
    y = np.asarray(success)
    require(y.shape == (2, 2, 8) and np.isin(y, [0, 1]).all(), "Expected binary 2 × 2 × 8")
    # Enumerate feasible choices instead of testing disjoint sets directly.
    common = y.mean(axis=1) * 100
    best = common.max(axis=1)
    identity = y.max(axis=2).mean(axis=1) * 100 - best
    worst = (best[:, None] - common).max(axis=0)
    optimal = sum(1 << k for k in range(8) if worst[k] == 0)
    return dict(stable=int(np.array_equal(y[0], y[1])),
                best_coarse=int(best[0]), best_fine=int(best[1]),
                identity_coarse=int(identity[0]), identity_fine=int(identity[1]),
                minimax_regret=int(worst.min()), common_optima_mask=optimal)


def net_bounds(paid, free, fee_points):
    """Two step rows × matched case columns, gross success in [0,1] for fixed rules."""
    p, b = np.asarray(paid, dtype=float), np.asarray(free, dtype=float)
    require(p.ndim == 2 and p.shape[0] == 2 and p.shape[1] and p.shape == b.shape,
            "Expected two matched, nonempty rows per option")
    require(all(((x >= 0) & (x <= 1)).all() for x in (p, b)) and 0 <= fee_points <= 100,
            "Check gross success and fee units")
    lo = (p.min(axis=0) - b.max(axis=0)).mean()
    hi = (p.max(axis=0) - b.min(axis=0)).mean()
    return 100 * lo - fee_points, 100 * hi - fee_points


def check_trace(trace, prefix, suffix, substeps):
    shapes = dict(cmd=(120, 3), sensors=(120, 20), tick=(120,), upright=(120,),
                  xy=(120, 2), raw=(120, substeps * 4, 9))
    for k, shape in shapes.items():
        require(trace[k].shape == shape and np.isfinite(trace[k]).all(), f"Invalid {k}")
    require(np.array_equal(trace["tick"], np.arange(1, 121)), "Tick shift")
    plan = schedule(prefix) + (suffix,) * 70
    actual = np.asarray([COMMAND[i] for i in plan], dtype=np.float32)
    require(np.array_equal(trace["cmd"], actual), "Action schedule mismatch")


def read_local(folder, step):
    """Engineering evaluator. Only derived correctness checks leave this function."""
    verify(folder / "manifest.json", PACKS[step])
    meta = json.loads((folder / "manifest.json").read_text())
    sub = (2, 4)[step]
    require(meta["downstream"] == "hold" and meta["split"] == "diagnostic-only" and
            meta["scenario"]["physics_dt_s"] == .005/sub and
            meta["clocks"] == dict(policy_hz=50, motor_hz=200, fork=50,
                                   total=120, physics_steps_per_motor=sub), "Pack mismatch")
    verify(folder / "trials.csv", meta["trials_sha256"])
    endpoints = {}
    packets = {}
    for name, info in meta["traces"].items():
        s, j, k = (info[key] for key in ("surface", "prefix", "suffix"))
        prefix = tuple(PREFIX)[j]
        surface = SURFACES[s]
        verify(folder / name, info["file_sha256"])
        with np.load(folder / name, allow_pickle=False) as data:
            tr = dict(data)
        check_trace(tr, PREFIX[prefix], k, sub)
        packet = tr["sensors"][:50]
        require(np.array_equal(packet, packets.setdefault((surface, prefix), packet.copy())),
                "Sibling suffix changed the prefix")
        endpoints[surface, prefix, k] = (tr["xy"][-1] * 1000, tr["upright"].min())
    require(len(endpoints) == 72, "Missing branch")
    return endpoints


def audit_local(coarse, fine, labels):
    """Compare every recomputed label with the pinned public engineering table."""
    verify(labels, LABELS)
    packs = (read_local(coarse, 0), read_local(fine, 1))
    with labels.open() as f:
        rows = list(csv.DictReader(f))
    require(len(rows) == 180, "Missing label rows")
    for row in rows:
        goal = GOALS[int(row["goal"])]
        radius = int(row["radius_mm"])
        keys = [(row["surface"], row["prefix"], k) for k in range(8)]
        for pack, field in zip(packs, ("coarse_mask", "fine_mask")):
            mask = 0
            for k, key in enumerate(keys):
                xy, up = pack[key]
                if up >= .5 and np.linalg.norm(xy - goal) <= radius:
                    mask |= 1 << k
            require(mask == int(row[field]), f"Mask mismatch at {row}")
        small = sum(1 << k for k, key in enumerate(keys)
                    if np.linalg.norm(packs[0][key][0] - packs[1][key][0]) <= 5)
        require(small == int(row["within_5_mask"]), "Position tolerance mismatch")
    print("144 held engineering traces agree with the 180 published mask pairs.")


def report():
    path = ROOT / "resolution" / "stability_labels.csv"
    verify(path, LABELS)
    with path.open() as f:
        masks = {(r["prefix"], int(r["goal"]), int(r["radius_mm"]), r["surface"]):
                 (int(r["coarse_mask"]), int(r["fine_mask"])) for r in csv.DictReader(f)}
    output = []
    for prefix, goal, radius in product(PREFIX, range(len(GOALS)), RADII):
        pair = np.array([masks[prefix, goal, radius, s] for s in ("fast", "slow")]).T
        flags = (pair[..., None] >> np.arange(8)) & 1
        output.append(dict(prefix=prefix, goal=goal, radius_mm=radius, **score(flags)))
    return output


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--packs", type=Path, nargs=2, metavar=("COARSE", "FINE"))
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    if opt.packs:
        audit_local(*opt.packs, ROOT / "resolution" / "stability_labels.csv")
    table = report()
    with opt.out.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=table[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)
