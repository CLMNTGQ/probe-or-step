"""Evaluate hidden changes and forecast interventions with paired random numbers."""
import json
import numpy as np
from experiment import GOALS, PROBE, RADIUS, SIGMA, WORK_COST, generate_bank, paired
from recurrent import features, N
from transfer import mixed_bank
from memory import fit, switches, RULES


def dry(rng, n):
    return generate_bank(rng.uniform([.8, .14], [1.12, .23], (n, 2)))


def histories(rng, n):
    return np.where(switches(rng, n)[..., None, None], dry(rng, n)[:, None], dry(rng, n)[:, None])


def train(seed):
    rng = np.random.default_rng(seed)
    n = 4096
    world = histories(rng, n)
    action = rng.integers(N, size=(n, 8))
    signal = world[np.arange(n)[:, None], np.arange(8), action, :3]
    x = features(action, signal + rng.normal(size=signal.shape)*SIGMA, rng.random(action.shape)<.15)
    return x, world[..., [0, 3]].reshape(n, 8, -1)


def play(net, world, goals, noise, first, masked=False, replay=None):
    n = len(goals)
    pose, observed, utility, hits = np.zeros((4, n))
    h, scores, gates, errors, prior = None, [], [], [], []
    for t in range(8):
        if t:
            prior.append(abs(pred[:, :, 0]-world[:, t, :, 0]).mean(1))
        if replay is not None:
            action = replay[:, t]
        elif t == 0:
            action = np.broadcast_to(first, (n,))
        else:
            d, w = pred[:, :PROBE, 0], np.maximum(0, pred[:, :PROBE, 1])
            if t % 2 == 0:
                d = (d[:, :, None]+d[:, None, :]).reshape(n, -1)
                w = (w[:, :, None]+w[:, None, :]).reshape(n, -1)
            err = goals[:, t//2, None]-observed[:, None]-d
            action = (np.minimum((err/RADIUS)**2, 36)+WORK_COST*w).argmin(1)
            if t % 2 == 0:
                action //= PROBE
        result = world[np.arange(n), t, action]
        measurement = result[:, :3]+noise[:, t]*SIGMA
        packet = features(action, measurement, np.full(n, masked and t == 0))
        h, raw, gate = net.step(packet, h)
        pred = raw.reshape(n, N, 2)
        gates.append(gate)
        errors.append(abs(pred[:, :, 0]-world[:, t, :, 0]).mean(1))
        pose += result[:, 0]
        observed += measurement[:, 0]
        utility -= WORK_COST*result[:, 3]
        if t % 2:
            hit = abs(pose-goals[:, t//2]) <= RADIUS
            utility += hit
            hits += hit
            scores.append(utility.copy())
    return tuple(np.stack(v, 1) for v in (scores, gates, errors, prior))


def forecast(net):
    rng = np.random.default_rng(92115)
    n = 256
    world = histories(rng, n)
    noise = rng.normal(size=(n, 8, 3))
    return np.array([[[play(net, world, np.broadcast_to(goal, (n, 4)), noise, a, mask)[0][:, -1].mean()
                       for a in range(N)] for goal in GOALS] for mask in (False, True)])


def evaluate():
    rng = np.random.default_rng(92406)
    n = 512
    a, b = dry(rng, n), dry(rng, n)
    drag = mixed_bank(rng.uniform([.8, .14], [1.12, .23], (n, 2)), rng.uniform(.3, 1.2, n))
    ids = rng.integers(len(GOALS), size=n)
    noise = rng.normal(size=(n, 8, 3))
    replay = rng.integers(1, PROBE, size=(n, 8))
    cases = dict(stable=a, replace=b, drag=drag)
    controls = {k: [] for k in cases}
    rows = {k: {r: [] for r in RULES} for k in cases}
    plans = {r: [] for r in RULES}
    for seed in [11, 29, 47]:
        x, y = train(seed)
        for rule in RULES:
            net = fit(x, y, seed, rule)
            q = forecast(net)
            plans[rule].append(q.tolist())
            full, masked = q.argmax(-1)[:, ids]
            for k, end in cases.items():
                world = np.where(np.arange(8)[None, :, None, None] < 4, a[:, None], end[:, None])
                args = net, world, GOALS[ids], noise
                score = play(*args, 2)[0]
                if rule == 'adaptive':
                    net.shuffle = True
                    randomized = play(*args, 2)[0]
                    net.shuffle = False
                    controls[k].append((score-randomized)[:, -1]-(score-randomized)[:, 1])
                _, gate, error, prior = play(*args, 2, replay=replay)
                chosen, blind = [play(*args, first)[0] for first in (full, masked)]
                rows[k][rule].append(dict(score=score, late=score[:, -1:]-score[:, 1:2],
                    gate=gate, mae=error, prior=prior, anticipation=chosen-blind, chosen=chosen))
    report = {}
    for k, methods in rows.items():
        means = {r: {m: np.mean([d[m] for d in runs], 0) for m in runs[0]} for r, runs in methods.items()}
        report[k] = {}
        for r, v in means.items():
            summary = {m: paired(arr) for m, arr in v.items()}
            summary['fit_scores'] = [d['score'].mean(0).tolist() for d in methods[r]]
            for base in ('latest', 'slow'):
                for m in ('late', 'mae', 'score'):
                    summary[m+'_vs_'+base] = paired(v[m]-means[base][m])
            summary['gate_vs_stable'] = paired(v['gate']-np.mean([d['gate'] for d in rows['stable'][r]], 0))
            report[k][r] = summary
    # Swapping gates couples the two halves. Bootstrap pairs of linked episodes.
    for k, samples in controls.items():
        delta = np.mean(samples, 0).reshape(2, n//2).mean(0)
        report[k]['adaptive']['late_vs_swapped'] = paired(delta[:, None])
    return dict(cases=report, forecast=plans)


if __name__ == '__main__':
    print(json.dumps(evaluate(), indent=2))
