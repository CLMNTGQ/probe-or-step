"""Generate deterministic 50 Hz sequences with held-out start IDs."""

import argparse
import gzip
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "microduck"))
from rollouts import Bench, FIRST

DESIGN = json.loads(Path(__file__).with_name("design.json").read_text())


def collect(bench, seed, supports, output, archive=None):
    rows = []

    def tick(cmd):
        rows.append(
            [
                bench.d.time,
                *cmd,
                *bench.p.get_base_ang_vel(),
                *bench.p.get_joint_pos_relative(),
                *bench.p.get_joint_vel(),
            ]
        )

    bench.record_tick = tick
    start = bench.reset(seed)
    history = np.array(rows)
    origin = bench.d.xpos[bench.root, :2].copy()
    rot = bench.d.xmat[bench.root].reshape(3, 3)
    yaw = np.arctan2(rot[1, 0], rot[0, 0])
    basis = np.array([[np.cos(yaw), -np.sin(yaw)], [np.sin(yaw), np.cos(yaw)]])
    sequences, poses, keys = [], [], []
    for support in supports:
        bench.m.geom_solref[bench.floor] = [support / 1000, 1]
        for branch, cmd in enumerate(FIRST.values()):
            bench.restore(start)
            rows.clear()
            first, signals = bench.run(cmd, DESIGN["first_ticks"])
            early = list(rows)
            fork = bench.snapshot()
            for action, continuation in enumerate(DESIGN["continuations"]):
                for ticks in DESIGN["motion_ticks"]:
                    bench.restore(fork)
                    rows.clear()
                    motion, _ = bench.run(continuation, ticks)
                    hold, _ = bench.run((0, 0, 0), DESIGN["hold_ticks"])
                    trajectory = np.vstack((first, motion, hold))
                    trajectory[:, :2] = (trajectory[:, :2] - origin) @ basis
                    trajectory[:, 2] = np.arctan2(
                        np.sin(trajectory[:, 2] - yaw), np.cos(trajectory[:, 2] - yaw)
                    )
                    if archive and action < 3 and ticks == 80:
                        ref = archive[
                            "firm" if support == 20 else "soft",
                            list(FIRST)[branch],
                            action,
                        ]
                        np.testing.assert_allclose(
                            trajectory[-10:, :3], ref["dwell"], atol=6e-9, rtol=0
                        )
                        np.testing.assert_allclose(
                            np.mean(signals**2, axis=0) ** 0.5, ref["feature"]
                        )
                    obs = np.array(early + rows)
                    np.testing.assert_allclose(np.diff(obs[:, 0]), 0.02, atol=1e-10)
                    pad = max(DESIGN["motion_ticks"]) - ticks
                    sequences.append(
                        np.pad(obs, ((0, pad), (0, 0)), constant_values=np.nan)
                    )
                    poses.append(
                        np.pad(trajectory, ((0, pad), (0, 0)), constant_values=np.nan)
                    )
                    keys.append((support, branch, action, ticks))
    np.savez_compressed(
        output / f"{seed}.npz",
        history=history.astype("f4"),
        keys=keys,
        signals=np.array(sequences, dtype="f4"),
        pose=np.array(poses, dtype="f4"),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ["rl", "walk", "output"]:
        p.add_argument("--" + key, type=Path, required=True)
    p.add_argument("--part", choices=["train", "development", "test"], required=True)
    p.add_argument("--shard", type=int, default=0)
    p.add_argument("--shards", type=int, default=1)
    p.add_argument("--verify", type=Path)
    a = p.parse_args()
    a.output.mkdir(exist_ok=True, parents=True)
    bench = Bench(a.rl.resolve(), a.walk)
    if a.verify:
        with gzip.open(a.verify, "rt") as f:
            saved = [json.loads(line) for line in f]
        collect(
            bench,
            1000,
            [20, 65],
            a.output,
            {
                (r["support"], r["branch"], r["action"]): r
                for r in saved
                if r["seed"] == 1000
            },
        )
    for seed in list(range(*DESIGN[a.part]))[a.shard :: a.shards]:
        collect(
            bench,
            seed,
            DESIGN["test_support_ms" if a.part == "test" else "train_support_ms"],
            a.output,
        )
