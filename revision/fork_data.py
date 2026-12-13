"""One history, three post-fork laws and a training-only measurement channel."""
from pathlib import Path
import numpy as np
from scipy.special import ndtr, softmax
from adapt_laws import CENTER, SPAN, sobol, packets, p, rng
from hybrid_plan import PAIR

WORLDS = np.array([[0, 1], [0, 2]])


def response(pairs, first, fit):
    anchor = packets(pairs)
    factor, drag = (.65, 2.4) if fit else (.50, 3.2)
    laws = np.stack([anchor, packets(pairs, reverse=factor),
                     packets(pairs, drag, quadratic=True)], axis=1)
    forward = laws[:, :, 7].copy()
    reverse = -forward.copy()
    # Attenuate only the reverse pulse in the asymmetric world.
    # (factor * F)/m = F/(m/factor). Frictional acceleration is unchanged.
    reverse[:, 1] = -packets(pairs / [factor, 1])[:, 7]
    signal = np.stack([forward, reverse], 2)
    pre = np.stack([anchor[:, 1], anchor[np.arange(len(first)), first]], 1)
    position = pre[..., 0].sum(1)
    moved = np.concatenate([np.zeros_like(signal[:, :, :1, 0]), signal[..., 0]], 2)
    x = position[:, None, None]+moved
    ends = x[..., None] + laws[:, :, None, PAIR[:, 0], 0] + laws[:, :, None, PAIR[:, 1], 0]
    return pre, signal, np.abs(ends-.13) <= p.RADIUS


def pushing(fit):
    n = 512 if fit else 256
    offset = int(not fit)
    pairs = CENTER + rng(240+offset).uniform(-1, 1, (n, 2))*SPAN
    first = np.arange(n) % 4
    pre, signal, hits = response(pairs, first, fit)
    history = pre + rng(242+offset).normal(size=pre.shape)*p.SIGMA
    return dict(pairs=pairs, first=first, x=history.reshape(n, -1), z=signal, hits=hits)


def walking(raw, fit):
    rows = slice(0, 32) if fit else slice(32, 64)
    e = raw['errors'][rows]
    hits = (e[..., 0] <= .01) & (e[..., 1] <= np.deg2rad(10)) & (e[..., 2] >= .5)
    return dict(first=np.arange(32) % 4, x=raw['history'][rows].reshape(32, -1),
                z=raw['signal'][rows].reshape(32, 3, 2, -1), hits=hits)


def decoder(z):
    # N x family x hidden member x motion x channel
    z = z[:, WORLDS]
    deviation = z.std(axis=(0, 2)).clip(1e-8)
    means = z.mean(0)
    weights = (means[:, 1]-means[:, 0])/deviation**2
    return weights, means.mean(1)


def channel(z, dec, push):
    weights, midpoint = dec
    score = ((z[:, WORLDS]-midpoint[:, None])*weights[:, None]).sum(-1)
    if push:
        sd = np.linalg.norm(weights*p.SIGMA, axis=-1)[:, None]
        positive = np.where(sd > 0, ndtr(score / np.where(sd > 0, sd, 1.)), 0.)
    else:
        positive = (score > 0).astype(float)
    one = np.concatenate([np.zeros_like(positive[..., :1]), positive], axis=-1)
    return np.stack([1-one, one], -1)


def joint(hits, bit):
    # Conditional on the public history and family. Sum over the fair coin.
    return (hits[:, WORLDS, :, None, :]*bit[..., None]).mean(2)


def banks(task, folder):
    if task == 'push':
        fit, val = pushing(True), pushing(False)
    else:
        with np.load(Path(folder)/'fork_walk.npz') as raw:
            assert np.array_equal(raw['seed'], np.arange(2026122300, 2026122364))
            fit, val = walking(raw, True), walking(raw, False)
    dec = decoder(fit['z'])
    mu, sd = fit['x'].mean(0), fit['x'].std(0).clip(1e-8)
    for d in (fit, val):
        d['norm'] = (d['x']-mu)/sd
        d['bit'] = channel(d['z'], dec, task == 'push')
        d['joint'] = joint(d['hits'], d['bit'])
    return fit, val, dec


def nonparametric(fit, x, first, local):
    out = []
    for row, u in zip(x, first):
        idx = np.flatnonzero(fit['first'] == u)
        if local:
            distance = np.square(fit['norm'][idx]-row).sum(1)
            idx = idx[np.argsort(distance, kind='stable')[:8]]
        out.append(fit['joint'][idx].mean(0))
    return np.array(out)


def analytical(dec, x, first):
    particles = CENTER+(2*sobol(244, 9, 2)-1)*SPAN
    out = np.empty((len(x), 2, 3, 2, len(PAIR)))
    for u in range(4):
        pre, signal, hits = response(particles, np.full(len(particles), u), True)
        means = joint(hits, channel(signal, dec, True))
        errors = (x[first == u].reshape(-1, 1, 2, 3)-pre[None])/p.SIGMA
        posterior = softmax(-.5*np.square(errors).sum((2, 3)), axis=1)
        out[first == u] = np.tensordot(posterior, means, axes=1)
    return out
