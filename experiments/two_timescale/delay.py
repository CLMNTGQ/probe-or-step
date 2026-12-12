"""Estimate conditional command success from paired releases, testing at 8s."""
import json
import numpy as np
from delayed import calibration, TARGET, ACCURACY, COST, value, paired


def samples(rng, n, rho, p, k):
    hidden = rng.integers(2, size=n)
    cue = hidden ^ (rng.random(n) >= p)
    sign = hidden ^ (rng.random(n) >= ACCURACY)
    for _ in range(k):
        hidden = np.where(rng.random(n)<rho, hidden, rng.integers(2, size=n))
    returns = (abs(calibration()[hidden]-TARGET) <= .025).astype(float)
    return cue, sign, returns


def fit(rho, p):
    outcomes, freq = [], []
    for k in (1, 3):
        cue, sign, reward = samples(np.random.default_rng(1160+k), 131072, rho, p, k)
        # Relative commands: follow cue or choose its opposite.
        match = (sign == cue)
        result = reward[np.arange(len(cue)), cue]
        freq.append(match.mean())
        outcomes.append([result[~match].mean(), result[match].mean(), result.mean()])
    return np.array(outcomes), np.mean(freq)


def run(rho, p, mode):
    outcomes, freq = fit(rho, p)
    if mode == 'linear':
        prob = outcomes.mean(0)
    else:
        # Assume the signed advantage decays exponentially with elapsed time.
        delta = outcomes-.5
        prob = .5 + np.sign(delta.mean(0))*np.sqrt(np.maximum(0, delta.prod(0)))
    best = .5 + abs(prob-.5)
    net = (1-freq)*best[0]+freq*best[1]-best[2]-COST
    cue, sign, reward = samples(np.random.default_rng(92407), 4096, rho, p, 2)
    ids = np.arange(len(cue))
    skip = reward[ids, cue ^ (prob[2]<.5)]
    test = reward[ids, cue ^ (prob[(sign==cue).astype(int)]<.5)]-COST
    selected = test if net>0 else skip
    reference = float(value(p, rho, 2))
    return dict(rho=rho, cue=p, estimate=float(net), analytic=reference, buy=bool(net>0),
                predicted_success=prob.tolist(), observed=paired((test-skip)[:, None])), np.stack(
                    [selected-skip, selected-test, selected, test, skip], 1)


def evaluate(mode):
    rows, values = zip(*(run(rho, p, mode) for rho in (1., .8, .5) for p in (.5, .95)))
    return dict(cases=rows, pooled=paired(np.mean(values, 0)))


if __name__ == '__main__':
    print(json.dumps({m: evaluate(m) for m in ['exponential','linear']}, indent=2))
