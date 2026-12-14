"""Rebuild the amendment 15 arrays without importing neural training libraries."""
from pathlib import Path
import csv
import numpy as np
from scipy.special import ndtr

ROOT = Path(__file__).resolve().parent
W = np.array([[0, 1], [0, 2]])
COST, EPS = .05, 1e-12
RADIUS = dict(walk=.01, push=.045)
LABEL = dict(walk=('80 ms', '35 ms'), push=('Reverse × 0.50', 'Quadratic 3.2'))
SIGMA = np.array([.012, 1., .42])
CMD = np.array([[0., .20], [2.4, .24], [3.8, .20], [5.4, .17],
                [-2.4, .24], [-3.8, .20], [-5.4, .17], [7.5, .075]])
PAIR = np.array(np.triu_indices(7))


def rng(i):
    return np.random.default_rng([20261212, 3, 0, i])


def packets(pairs, k=.8, quadratic=False, reverse=1.):
    """Same rest-to-rest pulse equations and evaluation order as adapt_laws.py."""
    f, t = CMD.T
    force = f*np.where(f < 0, reverse, 1.)
    mass, mu = pairs.T
    b = 9.81*mu[:, None]
    a = np.maximum(0., abs(force)/mass[:, None]-b)
    if quadratic:
        z = np.sqrt(a*k)*t
        speed = np.sqrt(a/k)*np.tanh(z)
        drive = np.log(np.cosh(z))/k
        coast_time = np.arctan(speed*np.sqrt(k/b))/np.sqrt(b*k)
        coast = np.log1p(k*speed**2/b)/(2*k)
    else:
        z = k*t
        speed = a*(-np.expm1(-z))/k
        drive = a*(z+np.expm1(-z))/k**2
        coast_time = np.log1p(k*speed/b)/k
        coast = (speed-b*coast_time)/k
    assert np.all(t+coast_time <= 2.)
    brake = np.divide(speed, coast_time, out=np.zeros_like(speed), where=coast_time > 0)
    return np.sign(force)[None, :, None]*np.stack([drive+coast, speed/t, -brake], -1)


def push(fit):
    n, factor, drag = (512, .65, 2.4) if fit else (256, .50, 3.2)
    first = np.arange(n) % 4
    lo, hi = np.array([.80, .14]), np.array([1.12, .23])
    pairs = (hi+lo)/2+rng(240+int(not fit)).uniform(-1, 1, (n, 2))*(hi-lo)
    anchor = packets(pairs)
    laws = np.stack([anchor, packets(pairs, reverse=factor), packets(pairs, drag, True)], 1)
    plus = laws[:, :, 7]
    minus = -plus.copy()
    minus[:, 1] = -packets(pairs/[factor, 1])[:, 7]
    z = np.stack([plus, minus], 2)
    pre = np.stack([anchor[:, 1], anchor[np.arange(n), first]], 1)
    x = pre+rng(242+int(not fit)).normal(size=pre.shape)*SIGMA
    d = np.concatenate([np.zeros((n, 3, 1)), z[..., 0]], 2)+pre[..., 0].sum(1)[:, None, None]
    ends = d[..., None]+laws[:, :, None, PAIR[0], 0]+laws[:, :, None, PAIR[1], 0]
    return dict(first=first, x=x.reshape(n, -1), z=z, pairs=pairs, e=abs(ends-.13))


def walk(fit):
    sl = slice(0, 32) if fit else slice(32, 64)
    with np.load(ROOT/'fork_walk.npz') as raw:
        assert np.array_equal(raw['seed'], np.arange(2026122300, 2026122364))
        errs = raw['errors'][sl]
        valid = (errs[..., 1] <= np.deg2rad(10)) & (errs[..., 2] >= .5)
        return dict(first=np.arange(32) % 4, x=raw['history'][sl].reshape(32, -1),
                    z=raw['signal'][sl].reshape(32, 3, 2, -1),
                    e=np.where(valid, errs[..., 0], np.inf))


def decoder(z):
    z = z[:, W]
    means = z.mean(0)
    return (means[:, 1]-means[:, 0])/z.std(axis=(0, 2)).clip(1e-8)**2, means.mean(1)


def channel(z, dec, task):
    weights, midpoint = dec
    score = ((z[:, W]-midpoint[:, None])*weights[:, None]).sum(-1)
    if task == 'push':
        sd = np.linalg.norm(weights*SIGMA, axis=-1)[:, None]
        positive = np.where(sd > 0, ndtr(score/np.where(sd > 0, sd, 1.)), 0.)
    else:
        positive = (score > 0).astype(float)
    one = np.concatenate([np.zeros_like(positive[..., :1]), positive], axis=-1)
    return np.stack([1-one, one], -1)


def joint(y, bit):
    # ... x member x movement x suffix, ... x member x movement x bit
    return (y[..., None, :]*bit[..., None]).mean(-4)


def best(v):
    return (v >= v.max(-1, keepdims=True)-EPS).argmax(-1)


def pick(v, i):
    return np.take_along_axis(v, i[..., None], axis=-1)[..., 0]


def choices(q):
    fee = np.array([0., COST, COST])
    b = q.sum(-2).max(-1)-fee
    f = q.max(-1).sum(-1)-fee
    return best(b), best(f), b, f


def banks(task):
    build = walk if task == 'walk' else push
    fit = build(True)
    dec = decoder(fit['z'])
    val = build(False)
    for d in (fit, val):
        d['bit'] = channel(d['z'], dec, task)
        d['hit'] = d['e'] <= RADIUS[task]
        assert not np.isnan(d['e']).any()
        assert np.isfinite(d['x']).all() and np.isfinite(d['z']).all()
    with np.load(ROOT/f'fork_{task}_values.npz') as raw:
        for k, v in [('first', val['first']), ('weights', dec[0]), ('midpoint', dec[1]),
                     ('hits', val['hit']), ('bit', val['bit'])]:
            np.testing.assert_array_equal(raw[k], v, err_msg=k)
        if task == 'push':
            for k, arg in [('history', 'x'), ('pairs', 'pairs'), ('signal', 'z')]:
                np.testing.assert_array_equal(raw[k], val[arg])
    q = joint(val['hit'][:, W], val['bit'])
    denied, allowed, b, f = choices(q)
    with (ROOT/'fork_contexts.csv').open() as file:
        rows = [r for r in csv.DictReader(file) if r['task'] == task and r['menu'] == 'signed']
    assert len(rows) == len(val['first'])*2
    for i, row in enumerate(rows):
        ix = divmod(i, 2)
        assert ix == (int(row['validation_row']), LABEL[task].index(row['family']))
        assert (denied[ix], allowed[ix]) == (int(row['denied']), int(row['allowed']))
        np.testing.assert_allclose([b[ix][0], b[ix][1:].max()+COST, f[ix][1:].max()+COST],
                                   [float(row[k]) for k in ('D','B','F')], atol=1e-14, rtol=0)
    return fit, val


if __name__ == '__main__':
    for name in RADIUS:
        a, b = banks(name)
        print(name, b['hit'].size, 'validation masks and', len(b['x'])*2, 'signed decisions matched')
