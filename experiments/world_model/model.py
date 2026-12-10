"""Small categorical RSSM at primitive boundaries, trained from proprioception."""

import torch
from torch import nn
from torch.nn import functional as F
from torch.distributions import Categorical

H, GROUPS, CLASSES = 32, 4, 4
Z = GROUPS * CLASSES
OBS = 62  # mean and standard deviation of each of 31 channels


def mlp(inputs, outputs):
    return nn.Sequential(
        nn.Linear(inputs, 48), nn.LayerNorm(48), nn.SiLU(), nn.Linear(48, outputs)
    )


class RSSM(nn.Module):
    def __init__(self):
        super().__init__()
        self.initial = nn.Parameter(torch.zeros(H))
        self.cell = nn.GRUCell(Z + 4, H)
        self.prior = mlp(H, Z)
        self.posterior = mlp(H + OBS, Z)
        self.decoder = mlp(H + Z, OBS)
        self.success = mlp(H + Z, 1)

    def state(self, h, obs=None, deterministic=False):
        logits = (
            self.prior(h) if obs is None else self.posterior(torch.cat([h, obs], -1))
        )
        probs = 0.99 * logits.reshape(-1, GROUPS, CLASSES).softmax(-1) + 0.01 / CLASSES
        index = probs.argmax(-1) if deterministic else Categorical(probs).sample()
        hard = F.one_hot(index, CLASSES).to(probs.dtype)
        z = (hard + probs - probs.detach()).flatten(1)
        return torch.cat([h, z], -1), probs

    def transition(self, state, action):
        return self.cell(torch.cat([state[:, H:], action], -1), state[:, :H])

    def loss(self, x, actions, y):
        h = self.initial.expand(len(x), -1)
        loss = 0
        for t in range(3):
            s, q = self.state(h, x[:, t])
            _, p = self.state(h)

            def kl(a, b):
                return (a * (a.log() - b.log())).sum((-1, -2)).mean().clamp_min(0.1)

            loss += (
                F.mse_loss(self.decoder(s), x[:, t])
                + 0.3 * kl(q.detach(), p)
                + 0.1 * kl(q, p.detach())
            )
            if t < 2:
                h = self.transition(s, actions[:, t])
        # Teach the success readout to score both filtered and imagined final states.
        imagined, _ = self.state(h)
        return loss + sum(
            F.binary_cross_entropy_with_logits(self.success(v).flatten(), y)
            for v in (s, imagined)
        )
