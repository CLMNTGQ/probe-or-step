"""Finite-horizon planning with an empirical contact channel in continuous MuJoCo."""
import json
import sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from pilot import (Planner, Bench, compose, current, relative, wrap, CONDITIONS,
                   FIRST, ACTIONS, RADIUS, ANGLE)

ARMS = ('full', 'blind', 'walk', 'roll', 'latest', 'myopic', 'uncertain', 'informed')
GOALS = np.array([[.12,.02,.4], [.10,.02,.30], [.075,.03,.60], [.14,.01,.15],
                  [.12,.03,.50], [.09,.015,.25], [.13,.03,.42], [.11,.02,.35]] * 2)
COST = np.array([0., .03, 0., .03])
TRANSITION = .85*np.eye(4) + .15/4


def schedule(seed):
    rng = np.random.default_rng(seed)
    i, j = int(rng.integers(4, 7)), int(rng.integers(10, 13))
    k = seed % 4
    a = CONDITIONS[k]
    b, c = CONDITIONS[k ^ 2], CONDITIONS[k ^ 1]
    if seed < 31008:
        b = c = a
    elif seed >= 31016:
        b, c = (48, .72), (34, .89)
    return [a]*i + [b]*(j-i) + [c]*(16-j)


def grid(n=12):
    return np.array([(a,b,c,n-a-b-c) for a in range(n+1) for b in range(n-a+1)
                     for c in range(n-a-b+1)]) / n


class World(Planner):
    def __init__(self, directory):
        super().__init__(directory)
        self.rewards = np.array([self.payoffs(g) for g in GOALS])
        self.channel = np.empty((4,4,4))
        for g in range(4):
            observed = self.dictionary[g, 1].argmax(-1)
            self.channel[g] = (np.eye(4)[observed].sum(0)+.25)/13
        self.grid = grid()
        self.tree = cKDTree(self.grid)
        self.cache = {blind: self.solve(blind) for blind in (False, True)}

    def branches(self, priors, blind):
        channel = self.channel.copy()
        if blind:
            channel[1::2] = .25
        joint = priors[:,None,None,:] * channel.transpose(0,2,1)[None]
        prob = joint.sum(-1)
        posterior = joint / prob[...,None]
        index = self.tree.query(posterior @ TRANSITION)[1]
        return prob, posterior, index

    def q(self, t, branches, future):
        prob, posterior, index = branches
        values = np.einsum('bgoc,cga->bgoa', posterior, self.rewards[t]).max(-1)
        return (prob*(values + future[index])).sum(-1) - COST

    def solve(self, blind):
        branches = self.branches(self.grid, blind)
        values = np.zeros((6,17,len(self.grid)))
        for h in range(1,6):
            for t in range(16):
                values[h,t] = self.q(t, branches, values[h-1,t+1]).max(1)
        return values

    def forecast(self, t, prior, blind=False, horizon=6):
        return self.q(t, self.branches(prior[None], blind), self.cache[blind][horizon-1,t+1])[0]


def mission(bench, model, seed, arm, friction, intervention=None, schedule_seed=None):
    bench.p.body_cmd[:] = 0
    bench.m.geom_friction[bench.floor] = friction
    bench.reset(seed)
    belief = np.full(4, .25)
    rows = []
    upright = True
    for t, (tau, scale) in enumerate(schedule(seed if schedule_seed is None else schedule_seed)):
        bench.m.geom_solref[bench.floor] = [tau/1000, 1.]
        bench.m.geom_friction[bench.floor, 0] = friction[0]*scale
        block_origin = current(bench)
        goal = compose(block_origin, GOALS[t])
        prior = belief @ TRANSITION if arm != 'latest' else np.full(4,.25)
        q = model.forecast(t, prior)
        blind = model.forecast(t, prior, True)
        myopic = model.forecast(t, prior, horizon=1)
        near = int(np.linalg.norm((np.array(CONDITIONS)-[tau,scale])/[45,.4], axis=1).argmin())
        choice = q.copy()
        if arm == 'blind':
            choice = blind
        elif arm in ('latest','myopic'):
            choice = myopic
        elif arm == 'informed':
            choice = model.rewards[t,near].max(-1)-COST
        elif arm in ('walk','roll','uncertain'):
            probe = arm == 'roll' or (arm == 'uncertain' and prior.max() < .7)
            choice[int(not probe)::2] = -np.inf
        g = int(choice.argmax())
        if intervention == (t, 'walk'):
            g = int(blind.argmax())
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
        observation = int(model.models[g,1].predict(np.r_[pose, trace][None])[0])
        belief = prior * model.channel[g,:,observation]
        belief /= belief.sum()
        if intervention == (t, 'erase'):
            belief = prior.copy()
        if arm == 'informed':
            belief = np.eye(4)[near]
        follow = int((belief @ model.rewards[t,:,g]).argmax())
        length = (50, 60)[follow // 5]
        move, _ = bench.run(ACTIONS[follow % 5], length)
        hold, _ = bench.run((0, 0, 0), 110 - ticks - length)
        upright &= min(initial[:, 3].min(), move[:, 3].min(), hold[:, 3].min()) >= .5
        d = np.linalg.norm(hold[-10:,:2]-goal[:2], axis=-1).max()
        a = abs(wrap(hold[-10:,2]-goal[2])).max()
        score = -d/RADIUS-a/ANGLE-COST[g]-5*(not upright)
        rows.append(dict(gesture=g, follow=follow, signal=observation, prior=prior.tolist(),
                         belief=belief.tolist(), full=q.tolist(), blind=blind.tolist(),
                         myopic=myopic.tolist(), distance=float(d), yaw=float(a), utility=float(score),
                         hit=int(upright and d<=RADIUS and a<=ANGLE), upright=bool(upright)))
    bench.m.geom_friction[bench.floor] = friction
    return rows


if __name__ == '__main__':
    _, fit, rl, walk, out, shard, count = sys.argv
    model = World(Path(fit))
    bench = Bench(Path(rl).resolve(), Path(walk))
    friction = bench.m.geom_friction[bench.floor].copy()
    for seed in range(31000+int(shard),31024,int(count)):
        for arm in ARMS:
            dest = Path(out)/f'{seed}-{arm}.json'
            dest.write_text(json.dumps(mission(bench, model, seed, arm, friction)))
