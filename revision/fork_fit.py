"""Forecast the joint success/observation table, before seeing any probe bit."""
from pathlib import Path
import sys
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from fork_data import banks, nonparametric, analytical
from adapt_laws import seed


def features(x, first):
    # Row-major history by family. No validation outcomes or physical labels.
    context = np.column_stack([x, np.eye(4)[first]])
    z = np.column_stack([np.repeat(context, 2, axis=0), np.tile(np.eye(2), (len(x), 1))])
    return torch.tensor(z, dtype=torch.float32)


class Forecast(nn.Module):
    def __init__(self, inputs, plans, recurrent):
        super().__init__()
        self.encode = nn.Sequential(nn.Linear(inputs, 32), nn.Tanh())
        self.plans = plans
        self.recurrent = recurrent
        if recurrent:
            self.move = nn.Linear(3, 32, bias=False)
            self.observe = nn.Linear(2, 32, bias=False)
            self.transition = nn.Linear(32, 32)
            self.measure = nn.Linear(32, 1)
            self.success = nn.Linear(32, plans)
        else:
            self.direct = nn.Sequential(nn.Linear(32, 32), nn.Tanh(), nn.Linear(32, 3+6*plans))

    def forward(self, history):
        z = self.encode(history)
        if self.recurrent:
            # One shared latent transition, first for motion, then for each possible reading.
            prior = torch.tanh(self.transition(z)[:, None]+self.move.weight.T)
            signal = self.measure(prior).squeeze(-1)
            after = torch.tanh(self.transition(prior)[:, :, None]+self.observe.weight.T)
            return signal, self.success(after)
        scores = self.direct(z)
        return scores[:, :3], scores[:, 3:].reshape(-1, 3, 2, self.plans)


def train(fit, query, recurrent, init):
    x = features(fit['norm'], fit['first'])
    q = features(*query)
    k = fit['hits'].shape[-1]
    bit = torch.tensor(fit['bit'].mean(2).reshape(-1, 3, 2), dtype=torch.float32)
    joint = torch.tensor(fit['joint'].reshape(-1, 3, 2, k), dtype=torch.float32)
    torch.manual_seed(init)
    net = Forecast(x.shape[1], k, recurrent)
    opt = torch.optim.AdamW(net.parameters(), lr=.003)
    for _ in range(300):
        prob, success = net(x)
        obs = F.binary_cross_entropy_with_logits(prob[:, 1:], bit[:, 1:, 1])
        # Exact expected BCE. The unused direct bit has zero mass.
        value = (bit[..., None]*F.softplus(success)-joint*success).sum(2).mean()
        opt.zero_grad()
        (obs+value).backward()
        opt.step()
    with torch.no_grad():
        prob, success = net(q)
        p = prob.double().sigmoid()
        p[:, 0] = 0.
        outcome = torch.stack([1-p, p], -1)[..., None]*success.double().sigmoid()
        return outcome.numpy().reshape(-1, 2, 3, 2, k)


def run(task, folder):
    fit, val, dec = banks(task, folder)
    query = val['norm'], val['first']
    out = dict(first=val['first'], hits=val['hits'], bit=val['bit'],
               weights=dec[0], midpoint=dec[1],
               frequency=nonparametric(fit, *query, False),
               local=nonparametric(fit, *query, True))
    if task == 'push':
        out.update(pairs=val['pairs'], history=val['x'], signal=val['z'],
                   physics=analytical(dec, val['x'], val['first']))
    out['seeds'] = [seed(245+i) for i in range(5)]
    for name in ('direct', 'rollout'):
        values = []
        for i, init in enumerate(out['seeds']):
            values.append(train(fit, query, name == 'rollout', init))
            print(task, name, i, flush=True)
        out[name] = np.stack(values)
    with (folder/f'fork_{task}_values.npz').open('xb') as f:
        np.savez_compressed(f, **out)


if __name__ == '__main__':
    run(sys.argv[1], Path(sys.argv[2]))
