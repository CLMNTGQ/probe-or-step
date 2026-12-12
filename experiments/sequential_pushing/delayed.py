"""Constructed delayed-release positive control with known contact model."""
import json
import numpy as np
from scipy.special import expit, logit
from experiment import physics, paired

MASS = np.array([.80, 1.12])
FRICTION = .18
TARGET = .20
WIDTH = .20
COST = .12
ACCURACY = .90
DISTANCE_SD = .012


def calibration():
    brake = FRICTION * 9.81
    acceleration = (brake + np.sqrt(brake**2 + 8 * TARGET * brake / WIDTH**2)) / 2
    commands = np.column_stack((acceleration * MASS, np.full(2, WIDTH)))
    distance = np.stack([physics(np.array([[mass, FRICTION]] * 2), commands)[:, 0]
                         for mass in MASS])
    np.testing.assert_array_equal(abs(distance - TARGET) <= .025, np.eye(2, dtype=bool))
    return distance


def advance(probability, retention, n=1):
    return .5 + (probability - .5) * retention**n


def update(probability, sign):
    return expit(logit(probability) + (2 * sign - 1) * logit(ACCURACY))


def value(probability, retention, delay):
    positive = ACCURACY * probability + (1 - ACCURACY) * (1 - probability)

    def correct(p):
        return .5 + abs(advance(p, retention, delay) - .5)

    informed = positive * correct(update(probability, 1)) + (1 - positive) * correct(update(probability, 0))
    return informed - correct(probability) - COST


def scenario(retention, reliability, delay, n=4096):
    rng = np.random.default_rng(90512)
    initial = rng.integers(2, size=n)
    cue = np.where(rng.random(n) < reliability, initial, 1 - initial)
    belief = np.where(cue == 1, reliability, 1 - reliability)
    sign = np.where(rng.random(n) < ACCURACY, initial, 1 - initial)
    noise = rng.normal(0, DISTANCE_SD, (4, n))
    states = [initial]
    for _ in range(4):
        states.append(np.where(rng.random(n) < retention, states[-1], rng.integers(2, size=n)))
    distance = calibration()

    def run(test, retain):
        posterior = update(belief, sign) if retain else belief.copy()
        total = np.full(n, -COST if test else 0.)
        scores = []
        for t in range(1, 5):
            posterior = advance(posterior, retention)
            if t >= delay:
                cmd = (posterior > .5).astype(int)
                travel = distance[states[t], cmd]
                total += abs(travel - TARGET) <= .025
                observation = travel + noise[t-1]
                err = (observation - distance[:, cmd]) / DISTANCE_SD
                posterior = expit(logit(posterior.clip(1e-12, 1-1e-12))
                                  + .5 * (err[0]**2 - err[1]**2))
            scores.append(total.copy())
        return np.stack(scores, axis=1)

    direct = run(False, False)
    probe = run(True, True)
    erase = run(True, False)
    predicted = value(belief, retention, delay)
    chosen = np.where(predicted[:, None] > 0, probe, direct)
    record = dict(retention=retention, reliability=reliability, delay_s=4*delay,
                  predicted_first_release_net=float(predicted.mean()),
                  test_rate=float((predicted > 0).mean()), probe_minus_skip=paired(probe-direct),
                  memory=paired(probe-erase))
    return record, chosen, probe, direct


def evaluate():
    cases = [scenario(r, p, k) for r in (1., .8, .5) for p in (.5, .95) for k in (1, 2, 3)]
    rows, selected, probe, direct = zip(*cases)
    # Reuse of common random numbers requires retaining all conditions within a draw.
    selected = np.mean(selected, axis=0)
    return dict(cases=rows, selected_minus_probe=paired(selected - np.mean(probe, axis=0)),
                selected_minus_skip=paired(selected - np.mean(direct, axis=0)))


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
