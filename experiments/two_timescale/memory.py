"""Fast contact embedding, persistent belief and action-response decoder."""
import numpy as np
import torch
from torch import nn

torch.set_num_threads(1)
RULES = ('latest', 'slow', 'adaptive')


def switches(rng, n):
    t = rng.integers(1, 8, n)
    t[:n//2] = 8
    return np.arange(8)[None] >= t[:, None]


class Memory(nn.Module):
    def __init__(self, x, y, rule):
        super().__init__()
        self.rule = rule
        for key, data in [('x', x), ('y', y)]:
            self.register_buffer(key+'m', data.mean((0, 1)))
            self.register_buffer(key+'s', data.std((0, 1)).clamp_min(.0001))
        self.fast = nn.Sequential(nn.Linear(x.size(-1), 64), nn.SiLU(), nn.Linear(64, 32))
        self.read = nn.Sequential(nn.Linear(32, 64), nn.SiLU(), nn.Linear(64, y.size(-1)))
        self.gate = nn.Sequential(nn.Linear(64, 32), nn.SiLU(), nn.Linear(32, 1), nn.Sigmoid())

    def update(self, z, h):
        a = torch.ones_like(z[:, :1])
        if h is None:
            return z, a
        if self.rule == 'adaptive':
            a = self.gate(torch.cat([z, (z-h).abs()], -1))
            if getattr(self, 'shuffle', False):
                a = a.roll(len(a)//2, dims=0)
        elif self.rule == 'slow':
            a = .25*a
        return h + a*(z-h), a

    @torch.no_grad()
    def step(self, packet, h):
        z = self.fast((torch.as_tensor(packet, dtype=torch.float32)-self.xm)/self.xs)
        h, a = self.update(z, h)
        return h, (self.read(h)*self.ys+self.ym).numpy(), a[:, 0].numpy()


def fit(x, y, seed, rule):
    torch.manual_seed(seed)
    x, y = [torch.as_tensor(v, dtype=torch.float32) for v in (x, y)]
    net = Memory(x, y, rule)
    x, y = (x-net.xm)/net.xs, (y-net.ym)/net.ys
    opt = torch.optim.AdamW(net.parameters(), lr=.003)
    for _ in range(24):
        for ids in torch.randperm(len(x)).split(256):
            h, states = None, []
            for z in net.fast(x[ids]).unbind(1):
                h, _ = net.update(z, h)
                states.append(h)
            loss = (net.read(torch.stack(states, 1))-y[ids]).square().mean()
            opt.zero_grad()
            loss.backward()
            opt.step()
    return net.eval()
