"""Amendment 14. Immutable development data and offline response tables."""
from copy import deepcopy
from pathlib import Path
import sys
import numpy as np
from scipy.stats import qmc
import torch
from torch import nn
from torch.nn import functional as F
from hybrid_physics import LOW, HIGH, Hybrid, nominal, p, rng

LAWS = ('stable', 'linear', 'quadratic', 'directional')
METHODS = ('narrow', 'fixed', 'bayes', 'plain_fixed', 'plain', 'jepa_fixed', 'jepa')
SPAN = HIGH - LOW
CENTER = (LOW + HIGH) / 2


def seed(stream):
    return int(rng(stream).integers(2**31))


def sobol(stream, power, dim):
    return qmc.Sobol(dim, scramble=True, seed=seed(stream)).random_base2(power)


def packets(pairs, beta=.8, quadratic=False, reverse=1.):
    """From rest to rest under an applied pulse, then free coasting."""
    f, t = p.COMMANDS.T
    force = f * np.where(f < 0, reverse, 1.)
    mass, mu = pairs.T
    b = 9.81 * mu[:, None]
    a = np.maximum(0., abs(force) / mass[:, None] - b)
    k = np.broadcast_to(np.asarray(beta), mass.shape)[:, None]
    assert np.all(k > 0)
    if quadratic:
        z = np.sqrt(a*k)*t
        speed = np.sqrt(a/k)*np.tanh(z)
        drive = np.log(np.cosh(z))/k
        coast_time = np.arctan(speed*np.sqrt(k/b))/np.sqrt(b*k)
        coast = np.log1p(k*speed**2/b)/(2*k)
    else:
        z = k*t
        speed = a*(-np.expm1(-z))/k
        drive = a*(z + np.expm1(-z))/k**2
        coast_time = np.log1p(k*speed/b)/k
        coast = (speed-b*coast_time)/k
    assert np.all(t+coast_time <= 2.)
    brake = np.divide(speed, coast_time, out=np.zeros_like(speed), where=coast_time > 0)
    return np.sign(force)[None, :, None]*np.stack([drive+coast, speed/t, -brake], -1)


def world(pairs, tag):
    return packets(pairs, **dict(stable={}, linear=dict(beta=2.4),
                   quadratic=dict(beta=2.4, quadratic=True),
                   directional=dict(reverse=.65))[tag])


class Conditional(Hybrid):
    """Use a latent drag hypothesis in addition to the nominal packet."""
    def __init__(self):
        super().__init__()
        self.step[0] = nn.Linear(37, 32)

    def forward(self, hypotheses):
        pairs = hypotheses[:, :2]
        u, t = torch.as_tensor(p.COMMANDS, dtype=pairs.dtype).T
        base = nominal(pairs)
        h = self.step(torch.cat([
            self.encode(base.abs()/self.scale),
            hypotheses[:, None].expand(-1, len(u), -1),
            torch.stack([u.abs()/7.5, t*4], 1)[None].expand(len(pairs), -1, -1)
        ], -1))
        factors = self.read(h).tanh().exp()
        a = base[..., 1].abs()*factors[..., 0]
        b = 9.81*pairs[:, 1, None]*factors[..., 1]
        d = .5*a*t.square()*(1+a/b)*factors[..., 2]
        return u.sign()[None, :, None]*torch.stack([d, a, -b*(a > 0)], -1), h


def train(i, aux):
    torch.manual_seed(seed(225+i))
    u = sobol(222, 9, 3)
    pairs = CENTER + (2*u[:, :2]-1)*SPAN
    beta = 1.6*u[:, 2]
    x = torch.tensor(np.column_stack([pairs, beta]), dtype=torch.float32)
    y = torch.tensor(packets(pairs, beta), dtype=torch.float32)
    sigma = torch.tensor(p.SIGMA, dtype=torch.float32)
    model = Conditional()
    teacher = deepcopy(model.encode).requires_grad_(False)
    opt = torch.optim.AdamW(model.parameters(), lr=.003)
    for _ in range(300):
        pred, state = model(x)
        loss = ((pred-y)/sigma).square().mean()
        if aux:
            code = teacher(y.abs()/model.scale)
            loss = loss + .25*(1-F.cosine_similarity(state, code, dim=-1)).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
        if aux:
            with torch.no_grad():
                for a, b in zip(teacher.parameters(), model.encode.parameters()):
                    a.lerp_(b, .01)
    return model.eval()


def grid():
    # The fourth Sobol dimension chooses the component. Each prefix stays balanced.
    u = sobol(223, 10, 4)
    adaptive = u[:, 3] < .5
    assert all(adaptive[:n].sum() == n//2 for n in (512, 1024))
    beta = np.where(adaptive, 1.6*u[:, 2], .8)
    return CENTER+(2*u[:, :2]-1)*SPAN, beta, adaptive


@torch.no_grad()
def lookup(model, pairs, beta):
    x = torch.tensor(np.column_stack([pairs, beta]), dtype=torch.float32)
    return model(x)[0].double().numpy()


def prepare(folder):
    pairs, beta, variable = grid()
    settings = CENTER + rng(220).uniform(-1, 1, (48, 2))*SPAN
    noise = rng(221).normal(size=(48, 8, 3, 3))*p.SIGMA
    data = dict(settings=settings, noise=noise, hypotheses=pairs, beta=beta,
                variable=variable, narrow=packets(CENTER+(pairs-CENTER)/2),
                fixed=packets(pairs), bayes=packets(pairs, beta),
                seeds=np.array([seed(225+i) for i in range(5)]))
    for law in LAWS:
        data['truth_'+law] = world(settings, law)
    for i in range(5):
        for key in ('plain', 'jepa'):
            model = train(i, key == 'jepa')
            data[key+str(i)] = lookup(model, pairs, beta)
            data[key+'_fixed'+str(i)] = lookup(model, pairs, np.full_like(beta, .8))
        print('trained paired models', i, flush=True)
    with (folder/'banks.npz').open('xb') as f:
        np.savez_compressed(f, **data)


if __name__ == '__main__':
    prepare(Path(sys.argv[1]))
