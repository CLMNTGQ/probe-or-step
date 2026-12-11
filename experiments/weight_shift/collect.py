"""Measure foot loads and task outcomes after equal-duration first movements."""

import argparse
from pathlib import Path
import sys
import json
import numpy as np
import mujoco as mj

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "microduck"))
from rollouts import Bench

ACTIONS = json.loads(
    (Path(__file__).resolve().parents[1] / "world_model/design.json").read_text()
)["continuations"]
FIRST = [(0.20, 0, 0), (0, 0, 1.0), (0, 0.08, 0)]


def collect(bench, seed, out, gestures=None):
    if gestures is None:
        gestures = [(cmd, 0.0) for cmd in FIRST]
    bench.p.body_cmd[:] = 0
    sole = [bench.m.geom(s + "_foot_collision").id for s in ["left", "right"]]
    bench.record_tick = None
    start = bench.reset(seed)
    origin = bench.d.xpos[bench.root, :2].copy()
    rot = bench.d.xmat[bench.root].reshape(3, 3)
    yaw = np.arctan2(rot[1, 0], rot[0, 0])
    basis = np.array([[np.cos(yaw), -np.sin(yaw)], [np.sin(yaw), np.cos(yaw)]])
    all_obs = []
    all_load = []
    all_pose = []
    all_dwell = []
    all_up = []
    for support in [20, 65]:
        for index, (cmd, roll) in enumerate([*gestures, ((0, 0, 0), 0.0)]):
            bench.restore(start)
            bench.m.geom_solref[bench.floor] = [support / 1000, 1]
            obs = []
            load = []

            def record(_):
                obs.append(
                    [
                        *bench.p.get_base_ang_vel(),
                        *bench.p.get_joint_pos_relative(),
                        *bench.p.get_joint_vel(),
                    ]
                )
                f = np.zeros(2)
                for ci, contact in enumerate(bench.d.contact):
                    ids = list(contact.geom)
                    if bench.floor not in ids:
                        continue
                    for j, g in enumerate(sole):
                        if g in ids:
                            w = np.zeros(6)
                            mj.mj_contactForce(bench.m, bench.d, ci, w)
                            f[j] += w[0]
                load.append(f)

            bench.p.body_cmd[3] = roll
            bench.record_tick = record
            p, _ = bench.run(cmd, 25)
            bench.record_tick = None
            all_obs.append(obs)
            all_load.append(load)
            p[:, :2] = (p[:, :2] - origin) @ basis
            p[:, 2] = np.arctan2(np.sin(p[:, 2] - yaw), np.cos(p[:, 2] - yaw))
            all_pose.append(p)
            bench.p.body_cmd[:] = 0
            if index == len(gestures):
                continue
            fork = bench.snapshot()
            for u in ACTIONS:
                bench.restore(fork)
                m, _ = bench.run(u, 60)
                h, _ = bench.run((0, 0, 0), 25)
                z = h[-10:].copy()
                z[:, :2] = (z[:, :2] - origin) @ basis
                z[:, 2] = np.arctan2(np.sin(z[:, 2] - yaw), np.cos(z[:, 2] - yaw))
                all_dwell.append(z[:, :3])
                all_up.append(min(p[:, 3].min(), m[:, 3].min(), h[:, 3].min()))
    np.savez_compressed(
        out / f"{seed}.npz",
        obs=np.array(all_obs, dtype="f4").reshape(2, 4, 25, 31),
        normal=np.array(all_load, dtype="f4").reshape(2, 4, 25, 2),
        pose=np.array(all_pose, dtype="f4").reshape(2, 4, 25, 4),
        dwell=np.array(all_dwell, dtype="f4").reshape(2, 3, 5, 10, 3),
        up=np.array(all_up, dtype="f4").reshape(2, 3, 5),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ["rl", "walk", "out"]:
        p.add_argument("--" + key, type=Path, required=True)
    for key in ["start", "count", "shards", "shard"]:
        p.add_argument("--" + key, type=int, required=True)
    a = p.parse_args()
    a.out.mkdir(exist_ok=True, parents=True)
    bench = Bench(a.rl.resolve(), a.walk)
    for seed in list(range(a.start, a.start + a.count))[a.shard :: a.shards]:
        collect(bench, seed, a.out)
