"""Finite-pulse Coulomb sliding, latent filtering and paired closed-loop evaluation."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.special import softmax
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# signed force (N) and pulse width (s); slot length 2 s
ORDINARY = np.array([[0, .20], [2.4, .24], [3.8, .20], [5.4, .17],
                     [-2.4, .24], [-3.8, .20], [-5.4, .17]])
COMMANDS = np.vstack([ORDINARY, [7.5, .075]])
PROBE = len(ORDINARY)
MODES = np.array([[.80, .14], [.80, .23], [1.12, .14], [1.12, .23]])
UNSEEN = np.array([[.87, .16], [.73, .25], [1.20, .12], [1.04, .20]])
GOALS = np.array([[.18, .35, .24, .45], [.09, .24, .12, .31],
                  [.25, .39, .23, .42]])
SIGMA = np.array([.012, 1.0, .42])
RADIUS, WORK_COST = .045, .05


def physics(context, commands):
    """Stop distance, accelerometer during drive/coast, and applied work."""
    mass, mu = context.T
    force, width = commands.T
    direction = np.sign(force)
    drive = np.maximum(0, abs(force) / mass - 9.81 * mu)
    velocity = drive * width
    stop_time = velocity / (9.81 * mu)
    if np.any(stop_time + width > 2):
        raise ValueError("A pulse extends beyond a control slot")
    driven = .5 * drive * width**2
    distance = direction * (driven + .5 * velocity * stop_time)
    coast = -direction * (velocity > 0) * 9.81 * mu
    return np.stack([distance, direction * drive, coast, abs(force) * driven], axis=-1)


def generate_bank(modes):
    return np.stack([physics(np.repeat(mode[None], len(COMMANDS), axis=0), COMMANDS)
                     for mode in modes])


def learn():
    # The learner sees repeated calibrating interactions with the same object.
    # Mass and friction labels are withheld from clustering and prediction.
    rng = np.random.default_rng(312)
    bank = generate_bank(MODES)
    true = rng.integers(4, size=384)
    training = bank[true].copy()
    training[:, :, :3] += rng.normal(size=(len(true), len(COMMANDS), 3)) * SIGMA / np.sqrt(8)
    descriptors = training[:, :, :3].reshape(len(true), -1)
    groups = KMeans(4, n_init=10, random_state=91).fit_predict(
        StandardScaler().fit_transform(descriptors))
    model = np.stack([training[groups == k].mean(0) for k in range(4)])
    # Calibration of the external categorical cue only; no true ID in filtering.
    mapping = np.array([np.bincount(groups[true == k], minlength=4).argmax() for k in range(4)])
    return model, mapping


def prior(cues, reliab):
    probs = np.full((len(cues), 4), (1 - reliab) / 3)
    probs[np.arange(len(cues)), cues] = reliab
    return probs


def update(belief, model, action, signal, channels):
    means = model[:, action, :channels].transpose(1, 0, 2)
    error = (signal[:, None, :channels] - means) / SIGMA[:channels]
    return softmax(np.log(np.maximum(belief, 1e-100)) - .5 * (error**2).sum(-1), axis=1)


def continue_action(model, belief, pose, target, tick):
    d = model[:, :PROBE, 0]
    work = model[:, :PROBE, 3]
    # At the first slot of each two-slot leg, consider all ordinary pairs.
    # At the next slot, replan using the actual measurement.
    if tick % 2 == 0:
        delta = (d[:, :, None] + d[:, None, :]).reshape(len(d), -1)
        cost = (work[:, :, None] + work[:, None, :]).reshape(len(d), -1)
    else:
        delta, cost = d, work
    residual = target[:, None, None] - pose[:, None, None] - delta[None]
    loss = np.minimum((residual / RADIUS)**2, 36) + WORK_COST * cost
    best = (loss * belief[:, :, None]).sum(1).argmin(1)
    return best // PROBE if tick % 2 == 0 else best


def rollout(model, world, initial, later, cue_prior, goals, noise, first,
            mask=False, forget=None, reactive=False, informed=False, switch=False):
    n = len(initial)
    belief = cue_prior.copy()
    alternate = cue_prior.copy()
    pose = np.zeros(n)
    sensed_pose = np.zeros(n)
    utility = np.zeros(n)
    hits = np.zeros(n)
    horizons, counts = [], []
    for t in range(8):
        context = initial if t < 4 else later
        goal = goals[:, t // 2]
        if switch and t == 4:
            belief = (1 - belief) / (belief.shape[1] - 1)
            alternate = (1 - alternate) / (alternate.shape[1] - 1)
        if informed:
            belief = np.eye(4)[context]
        if t == 0 and first is not None:
            action = np.broadcast_to(first, (n,))
        else:
            action = continue_action(model, belief, sensed_pose, goal, t)
        result = world[context, action]
        pose += result[:, 0]
        signal = result[:, :3] + SIGMA * noise[:, t]
        # Encoder measures per-slot displacement (odometry), not absolute truth.
        sensed_pose += signal[:, 0]
        base = cue_prior if reactive else belief
        belief = update(base, model, action, signal, 1 if t == 0 and mask else 3)
        alternate = update(alternate, model, action, signal, 1 if t == 0 else 3)
        if forget is not None and t == forget:
            belief = alternate.copy()
        utility -= WORK_COST * result[:, 3]
        if t % 2 == 1:
            hit = abs(pose - goal) <= RADIUS
            hits += hit
            utility += hit
            horizons.append(utility.copy())
            counts.append(hits.copy())
    return np.stack(horizons, 1), np.stack(counts, 1)


def plan_scores(model, goal, belief, switch, key):
    # All first commands receive the same future draws. The model anticipates
    # a possible change at the midpoint only when the scenario announces it.
    rng = np.random.default_rng(4400 + key)
    n = 384
    state = rng.choice(len(belief), n, p=belief)
    later = (state + rng.integers(1, len(belief), n)) % len(belief) if switch else state
    args = (model, model, state, later, np.tile(belief, (n, 1)), np.tile(goal, (n, 1)),
            rng.normal(size=(n, 8, 3)))
    scores = []
    for masked in (False, True):
        scores.append(np.stack([rollout(*args, a, mask=masked, switch=switch)[0].mean(0)
                                for a in range(len(COMMANDS))]))
    return scores


def plans(model, goal, belief, switch, key):
    full, reduced = plan_scores(model, goal, belief, switch, key)
    return [int(full[:, -1].argmax()), int(reduced[:, -1].argmax()),
            int(full[:PROBE, -1].argmax())], float(full[PROBE,-1] - full[:PROBE,-1].max())


def paired(values):
    rng = np.random.default_rng(9820)
    idx = rng.integers(len(values), size=(2000, len(values)))
    return dict(mean=values.mean(0).tolist(),
                ci95=np.quantile(values[idx].mean(1), [.025, .975], axis=0).T.tolist())


def evaluate(n):
    model, mapping = learn()
    rng = np.random.default_rng(92401)
    initial = rng.integers(4, size=n)
    changed = (initial + rng.integers(1, 4, n)) % 4
    goals = rng.integers(len(GOALS), size=n)
    noise = rng.normal(size=(n, 8, 3))
    wrong = (initial + rng.integers(1, 4, n)) % 4
    cue_draw = rng.random(n)
    reports = {}
    for scenario, reliability, switch, modes in [
        ("persistent", .25, False, MODES), ("switch", .25, True, MODES),
        ("reliable", .9, False, MODES), ("unseen", .25, False, UNSEEN)]:
        cues = mapping[np.where(cue_draw < reliability, initial, wrong)]
        p = prior(cues, reliability)
        future = changed if switch else initial
        world = generate_bank(modes)
        chosen = np.empty((n, 3), dtype=int)
        predictions = []
        for g, goal in enumerate(GOALS):
            for c in (range(4) if reliability > .25 else [0]):
                mask = (goals == g) & ((cues == c) if reliability > .25 else True)
                actions, margin = plans(model, goal, prior(np.array([c]), reliability)[0], switch, g*4+c)
                chosen[mask] = actions
                predictions.append(dict(goal=g, cue=c if reliability>.25 else None,
                                        actions=actions, probe_margin=margin))
        args = (model, world, initial, future, p, GOALS[goals], noise)
        u, h = rollout(*args, chosen[:, 0], switch=switch)
        ref = rollout(*args, chosen[:, 2], switch=switch)[0]
        pose_choice = rollout(*args, chosen[:, 1], switch=switch)[0]
        probe, probe_hits = rollout(*args, PROBE, switch=switch)
        masked_probe, masked_hits = rollout(*args, PROBE, mask=True, switch=switch)
        trace_gain = probe - masked_probe
        direct_trace_gain = ref - rollout(*args, chosen[:, 2], mask=True, switch=switch)[0]
        dock_effect = np.diff(probe_hits - masked_hits, axis=1, prepend=0)
        by_goal = {
            str(g): paired((probe - ref)[goals == g]) for g in range(len(GOALS))
            if (goals == g).any()
        }
        # The informed reference knows mass/friction and the dynamics equations.
        oracle, oracle_hits = rollout(world, world, initial, future, p, GOALS[goals], noise,
                                      None, informed=True)
        reactive = rollout(*args, None, reactive=True, switch=switch)[0]
        history_reference = rollout(*args, None, switch=switch)[0]
        reports[scenario] = dict(history_vs_latest=paired(history_reference-reactive),
                                 informed_vs_history=paired(oracle-history_reference),predictions=predictions, probe_rate=float((chosen[:,0]==PROBE).mean()),
                                 success_count=h.mean(0).tolist(), net_utility=u.mean(0).tolist(),
                                 informed_hits=oracle_hits.mean(0).tolist(),
                                 gain_over_direct=paired(u-ref), anticipation=paired(u-pose_choice),
                                 forced_probe_gain=paired(probe-ref), forced_trace=paired(trace_gain),
                                 trace_dock_effect=paired(dock_effect),
                                 differential_trace=paired(trace_gain-direct_trace_gain),
                                 probe_minus_direct_by_goal=by_goal,
                                 memory={str(k):paired(probe-rollout(*args, PROBE, forget=k, switch=switch)[0])
                                         for k in (1,3,6)}, gain_over_reactive=paired(u-reactive))
    return reports


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--episodes", type=int, default=512)
    cli.add_argument("--output", type=Path, required=True)
    args = cli.parse_args()
    args.output.write_text(json.dumps(evaluate(args.episodes), indent=2) + "\n")
