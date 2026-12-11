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
FIRST = [((0.20, 0, 0), 0), ((0, 0, 0), np.deg2rad(10)),
         ((0, 0, 0), np.deg2rad(-10))]
CONDITIONS = [(tau, scale) for tau in (20, 65) for scale in (0.6, 1.0)]


def collect(bench, seed, out, gestures=None, first_ticks=25, continuation_ticks=None):
    if gestures is None:
        gestures = FIRST
    if continuation_ticks is None:
        continuation_ticks = 85 - first_ticks
    hold_ticks = 110 - first_ticks - continuation_ticks
    bench.p.body_cmd[:] = 0
    sole = [bench.m.geom(s + "_foot_collision").id for s in ["left", "right"]]
    bench.record_tick = None
    nominal_solref = bench.m.geom_solref[bench.floor].copy()
    start = bench.reset(seed)
    origin = bench.d.xpos[bench.root, :2].copy()
    rot = bench.d.xmat[bench.root].reshape(3, 3)
    yaw = np.arctan2(rot[1, 0], rot[0, 0])
    basis = np.array([[np.cos(yaw), -np.sin(yaw)], [np.sin(yaw), np.cos(yaw)]])
    all_obs = []
    all_load = []
    all_pose = []
    all_up = []
    recorded_gestures = len(gestures) + 1
    paths = []
    nominal_friction = bench.m.geom_friction[bench.floor].copy()
    for support, scale in CONDITIONS:
        bench.m.geom_friction[bench.floor, 0] = nominal_friction[0] * scale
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
            p, _ = bench.run(cmd, first_ticks)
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
                m, _ = bench.run(u, continuation_ticks)
                h, _ = bench.run((0, 0, 0), hold_ticks)
                z = np.concatenate((p, m, h))
                z[:first_ticks, :2] = z[:first_ticks, :2] @ basis.T + origin
                z[:first_ticks, 2] += yaw
                z[:, :2] = (z[:, :2] - origin) @ basis
                z[:, 2] = np.arctan2(np.sin(z[:, 2] - yaw), np.cos(z[:, 2] - yaw))
                paths.append(z)
                all_up.append(min(p[:, 3].min(), m[:, 3].min(), h[:, 3].min()))
    bench.m.geom_friction[bench.floor] = nominal_friction
    bench.m.geom_solref[bench.floor] = nominal_solref
    np.savez_compressed(
        out / f"{seed}.npz",
        obs=np.array(all_obs, dtype="f4").reshape(len(CONDITIONS), recorded_gestures, first_ticks, 31),
        normal=np.array(all_load, dtype="f4").reshape(len(CONDITIONS), recorded_gestures, first_ticks, 2),
        pose=np.array(all_pose, dtype="f4").reshape(len(CONDITIONS), recorded_gestures, first_ticks, 4),
        conditions=np.array(CONDITIONS),
        trajectories=np.array(paths, dtype="f4").reshape(
            len(CONDITIONS), len(gestures), len(ACTIONS), 110, 4
        ),
        up=np.array(all_up, dtype="f4").reshape(len(CONDITIONS), len(gestures), len(ACTIONS)),
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ["rl", "walk", "out"]:
        cli.add_argument("--" + key, type=Path, required=True)
    for key in ["start", "count", "shards", "shard"]:
        cli.add_argument("--" + key, type=int, required=True)
    cli.add_argument("--first-ticks", type=int, choices=(15, 25), default=25)
    cli.add_argument("--walk-and-roll", action="store_true")
    cli.add_argument("--continuation-ticks", type=int, choices=(50, 60, 70))
    args = cli.parse_args()
    if args.continuation_ticks is not None and args.first_ticks + args.continuation_ticks > 85:
        cli.error("The schedule must leave at least 25 hold ticks")
    args.out.mkdir(exist_ok=True, parents=True)
    bench = Bench(args.rl.resolve(), args.walk)
    for seed in range(args.start + args.shard, args.start + args.count, args.shards):
        gestures = FIRST[:2] if args.walk_and_roll else FIRST
        collect(bench, seed, args.out, gestures, args.first_ticks, args.continuation_ticks)
