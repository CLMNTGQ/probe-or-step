"""Replan from a context belief without resetting between consecutive robot blocks."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
from scipy.special import softmax
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "adaptation_sweep"))
from collect import ACTIONS, Bench, CONDITIONS, FIRST
from stop_menu import load
from timing import estimate

POLICIES = ("history", "latest", "masked_first", "pose_announcement", "informed")
RADIUS, ANGLE = .08, np.deg2rad(20)


def wrap(angle):
    return np.arctan2(np.sin(angle), np.cos(angle))


def compose(origin, local):
    cs, sn = np.cos(origin[2]), np.sin(origin[2])
    return np.stack((origin[0] + cs * local[..., 0] - sn * local[..., 1],
                     origin[1] + sn * local[..., 0] + cs * local[..., 1],
                     wrap(origin[2] + local[..., 2])), axis=-1)


def relative(origin, pose):
    diff = pose[..., :2] - origin[:2]
    cs, sn = np.cos(origin[2]), np.sin(origin[2])
    return np.stack((cs * diff[..., 0] + sn * diff[..., 1],
                     -sn * diff[..., 0] + cs * diff[..., 1],
                     wrap(pose[..., 2] - origin[2])), axis=-1)


def current(bench):
    rotation = bench.d.xmat[bench.root].reshape(3, 3)
    return np.array([*bench.d.xpos[bench.root, :2], np.arctan2(rotation[1, 0], rotation[0, 0])])


class Planner:
    def __init__(self, directory):
        paths, features = load(directory, 20000, 24)
        self.paths = paths[..., -10:, :3]
        self.models, self.dictionary = {}, {}
        labels = np.tile(np.arange(4), 12)
        for group, views in enumerate(features):
            for movement in range(2):
                gesture = 2 * group + movement
                for view, feature in enumerate(views):
                    data = feature[:, :, movement]
                    model = make_pipeline(StandardScaler(), LinearDiscriminantAnalysis(
                        solver="lsqr", shrinkage="auto"))
                    model.fit(data[:12].reshape(48, -1), labels)
                    self.models[gesture, view] = model
                    self.dictionary[gesture, view] = model.decision_function(
                        data[12:].reshape(48, -1)).reshape(12, 4, 4)

    def payoffs(self, target):
        distance = np.linalg.norm(self.paths[..., :2] - target[:2], axis=-1).max(-1)
        angle = abs(wrap(self.paths[..., 2] - target[2])).max(-1)
        # Continuous tracking objective avoids arbitrary choices outside tolerance.
        return -(distance / RADIUS + angle / ANGLE).mean(0)

    def choose(self, payoff, prior, view):
        values = []
        for g in range(4):
            posterior = softmax(self.dictionary[g, view] + np.log(prior), axis=-1)
            returns = (posterior @ payoff[:, g]).max(-1)
            values.append((returns @ prior).mean())
        return int(np.argmax(values))


def mission(bench, planner, seed, switch, policy, friction):
    bench.p.body_cmd[:] = 0
    bench.m.geom_friction[bench.floor] = friction
    bench.reset(seed)
    origin = current(bench)
    target = np.zeros(3)
    belief = np.full(4, .25)
    hits, error, actions = [], [], []
    upright = True
    for t in range(8):
        ctx = (seed % 4 + (2 if switch and t >= 4 else 0)) % 4
        tau, scale = CONDITIONS[ctx]
        bench.m.geom_solref[bench.floor] = [tau / 1000, 1.]
        bench.m.geom_friction[bench.floor, 0] = friction[0] * scale
        target = compose(target, np.array([.12, .02, .40]))
        block_origin = current(bench)
        goal = compose(origin, target)
        payoff = planner.payoffs(relative(block_origin, goal))
        prior = .98 * belief + .02 / 4
        first_view = int(t > 0 or policy != "pose_announcement")
        if policy == "informed":
            g = int(payoff[ctx].max(-1).argmax())
        else:
            g = planner.choose(payoff, prior, first_view)
        ticks = (15, 25)[g // 2]
        cmd, roll = FIRST[g % 2]
        signals = []

        def record(_):
            signals.append([*bench.p.get_base_ang_vel(), *bench.p.get_joint_pos_relative(),
                            *bench.p.get_joint_vel()])

        bench.record_tick = record
        bench.p.body_cmd[3] = roll
        initial, _ = bench.run(cmd, ticks)
        bench.p.body_cmd[:] = 0
        bench.record_tick = None
        pose = np.r_[relative(block_origin, initial[-1, :3]), initial[-1, 3]]
        trace = np.log(np.maximum(1e-8, np.sqrt(np.mean(np.square(signals[-20:]), axis=0))))
        view = int(policy != "masked_first" or t > 0)
        obs = np.r_[pose, trace] if view else pose
        logits = planner.models[g, view].decision_function(obs[None])[0]
        if policy == "informed":
            belief = np.eye(4)[ctx]
        else:
            belief = softmax(logits + np.log(np.full(4, .25) if policy == "latest" else prior))
        follow = int((belief @ payoff[:, g]).argmax())
        length = (50, 60)[follow // 5]
        move, _ = bench.run(ACTIONS[follow % 5], length)
        hold, _ = bench.run((0, 0, 0), 110 - ticks - length)
        upright &= min(initial[:, 3].min(), move[:, 3].min(), hold[:, 3].min()) >= .5
        actions.append([g, follow])
        if t % 2:
            d = np.linalg.norm(hold[-10:, :2] - goal[:2], axis=-1).max()
            a = abs(wrap(hold[-10:, 2] - goal[2])).max()
            hits.append(int(upright and d <= RADIUS and a <= ANGLE))
            error.append(float(d))
    bench.m.geom_friction[bench.floor] = friction
    return dict(hits=hits, error=error, actions=actions, upright=bool(upright))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("fit", "rl", "walk", "output"):
        cli.add_argument(name, type=Path)
    cli.add_argument("--shard", type=int, default=0)
    cli.add_argument("--shards", type=int, default=1)
    args = cli.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    planner = Planner(args.fit)
    bench = Bench(args.rl.resolve(), args.walk)
    friction = bench.m.geom_friction[bench.floor].copy()
    for seed in range(28000 + args.shard, 28024, args.shards):
        record = {str(switch): {policy: mission(bench, planner, seed, switch, policy, friction)
                                for policy in POLICIES} for switch in (False, True)}
        (args.output / f"{seed}.json").write_text(json.dumps(record))
