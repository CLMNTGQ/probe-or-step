"""One online filter per model. The same prospect integration for every method."""
from pathlib import Path
import sys
import numpy as np
from scipy.special import ndtri, softmax
from adapt_laws import METHODS, LAWS, p, sobol
from hybrid_plan import proposal, contexts, choose, decision, table, PAIR

BUDGETS = ((512, 64, 48, 8), (1024, 128, 12, 4))


def evaluate(bank, variable, ctx, count):
    first, x, w, z = ctx
    shape = first.shape
    suffix = np.full((*shape, 3), 255, dtype='u1')
    forecast = np.zeros((*shape, 3))
    mismatch = np.zeros(shape)
    distance = np.zeros((*shape, 2, 7))
    draws = sobol(224, 7, 4)[:count]
    for a in range(7):
        r, c = np.where(first == a)
        for start in range(0, len(r), 32):
            rows = r[start:start+32], c[start:start+32]
            # No access to z (the optional packet) until forecasts are committed.
            direct, blind, forecast[rows], lp, plans = choose(
                bank, a, x[rows], w[rows], (draws[:, 0], ndtri(draws[:, 1:])))
            weights = softmax(lp, axis=1)
            mismatch[rows] = weights @ variable
            error = (z[rows][:, None]-bank[:, p.PROBE])/p.SIGMA
            updated = softmax(lp-.5*np.square(error).sum(2), axis=1)
            informed = decision(updated @ plans)[0]
            suffix[rows] = np.stack([direct, blind, informed], 1)
            distance[rows] = np.stack([weights, updated], 1) @ bank[:, :7, 0]
    assert suffix.max() < len(PAIR) and np.isfinite(forecast).all()
    return suffix, forecast, mismatch, distance


def score(truth, first, suffix):
    hit = np.zeros_like(suffix, dtype=bool)
    for a in range(7):
        r, c = np.where(first == a)
        for s in range(3):
            hit[r, c, s] = table(truth, a, bool(s))[r, suffix[r, c, s]]
    return hit


def run(folder, cache, i):
    first = proposal(cache, i)
    with np.load(folder/'banks.npz') as raw:
        data = dict(raw)
    result = {}
    for tag in LAWS:
        truth = data['truth_'+tag]
        ctx = contexts(truth, data['noise'], first)
        result[tag+'_first'] = ctx[0].astype('u1')
        for n, b, pairs, trials in BUDGETS:
            sub = tuple(x[:pairs, :trials] for x in ctx)
            for name in METHODS:
                key = name if name in data else name+str(i)
                suffix, forecast, mismatch, distance = evaluate(
                    data[key][:n], data['variable'][:n], sub, b)
                prefix = f'{tag}_{n}_{name}_'
                result[prefix+'hit'] = score(truth[:pairs], sub[0], suffix)
                result[prefix+'suffix'] = suffix
                result[prefix+'forecast'] = forecast
                if n == 512 and name in ('plain', 'jepa', 'bayes'):
                    result[prefix+'mismatch'] = mismatch
                    result[prefix+'mse'] = np.mean(
                        (distance-truth[:pairs, None, None, :7, 0])**2, axis=-1)
        print('evaluated', i, tag, flush=True)
    with (folder/f'online{i}.npz').open('xb') as f:
        np.savez_compressed(f, **result)


def pack(folder):
    with np.load(folder/'banks.npz') as raw:
        data = {k: raw[k] for k in ('settings', 'noise', 'seeds')}
    for i in range(5):
        with np.load(folder/f'online{i}.npz') as raw:
            for k, v in raw.items():
                data.setdefault(k, []).append(v)
    with (folder/'adapt.npz').open('xb') as f:
        np.savez_compressed(f, **data)


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    if len(sys.argv) == 2:
        pack(folder)
    else:
        run(folder, Path(sys.argv[2]), int(sys.argv[3]))
