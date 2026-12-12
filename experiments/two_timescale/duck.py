"""Matched walking starts, live sensor feedback, no resets between blocks."""
from pathlib import Path
import sys
import json
import numpy as np
import torch
from pilot import (load, Bench, compose, current, relative, wrap, CONDITIONS,
                   FIRST, ACTIONS, RADIUS, ANGLE)
from memory import switches, fit, RULES


def train(directory, independent=False):
    paths, features = load(directory, 20000, 24)
    packets = np.concatenate([v[1] for v in features], axis=2)
    rng = np.random.default_rng(11)
    n = 4096
    support = (rng.integers(4, size=(n, 1)) + switches(rng, n)*rng.integers(1, 4, (n, 1))) % 4
    reset, gesture = rng.integers(24, size=(n, 8)), rng.integers(4, size=(n, 8))
    x = np.concatenate([np.eye(4)[gesture], packets[reset, support, gesture]], -1)
    if independent:
        # Keep support, randomize nuisance variables of the target independently.
        reset = rng.integers(24, size=reset.shape)
    y = paths[reset, support, :, :, -1, :3].reshape(n, 8, -1)
    return {rule: fit(x, y, 11, rule) for rule in RULES}


def mission(bench, net, seed, switch, friction):
    bench.p.body_cmd[:] = 0
    bench.m.geom_friction[bench.floor] = friction
    bench.reset(seed)
    origin = current(bench)
    target = np.zeros(3)
    h, tight, gates = None, [], []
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
        g = 2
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
        h, pred, gate = net.step(np.r_[np.eye(4)[g], pose, trace][None], h)
        gates.append(float(gate[0]))
        diff = pred.reshape(4, 10, 3)[g] - relative(block_origin, goal)
        follow = int(np.argmin(np.linalg.norm(diff[:, :2], axis=1)/RADIUS
                               + abs(wrap(diff[:, 2]))/ANGLE))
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
            tight.append(int(upright and d <= .04 and a <= ANGLE/2))
    bench.m.geom_friction[bench.floor] = friction
    return dict(tight=tight, gates=gates, hits=hits, error=error, actions=actions, upright=bool(upright))


if __name__ == '__main__':
    if sys.argv[1] in ('fit', 'independent'):
        torch.save(train(Path(sys.argv[2]), sys.argv[1] == "independent"), sys.argv[3])
    else:
        _, weights, rl, walk, directory, shard, count = sys.argv[:7]
        # Only load locally trained networks.
        models = torch.load(weights, weights_only=False, map_location='cpu')
        bench = Bench(Path(rl).resolve(), Path(walk))
        friction = bench.m.geom_friction[bench.floor].copy()
        start = 29000
        if len(sys.argv) > 7:
            start = 30000
            original = torch.load(sys.argv[7], weights_only=False, map_location='cpu')
            models.update({'original_'+k: v for k, v in original.items()})
        for seed in range(start + int(shard), start + 24, int(count)):
            record = {str(s): {k: mission(bench, m, seed, s, friction)
                               for k, m in models.items()} for s in (False, True)}
            (Path(directory) / f'{seed}.json').write_text(json.dumps(record))
