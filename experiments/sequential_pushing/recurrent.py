"""Learn an action-conditioned outcome state from noisy contact histories."""
import json
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from experiment import COMMANDS, GOALS, PROBE, RADIUS, SIGMA, WORK_COST, generate_bank, paired
from transfer import mixed_bank

torch.set_num_threads(1)
N = len(COMMANDS)
FEATURES = N + 4
SCALE = np.array([.3, 5., 2.])


class Predictor(nn.Module):
    def __init__(self, memory):
        super().__init__()
        self.memory = memory
        self.cell = nn.GRU(FEATURES, 32, batch_first=True)
        self.head = nn.Sequential(nn.Linear(32, 48), nn.SiLU(), nn.Linear(48, 2 * N))

    def forward(self, inputs):
        batch, steps, _ = inputs.shape
        data = inputs if self.memory else inputs.reshape(-1, 1, FEATURES)
        latent = self.cell(data)[0].reshape(batch, steps, 32)
        return self.head(latent).reshape(batch, steps, N, 2)


def features(actions, sensors, missing):
    scaled = sensors / SCALE
    scaled[..., 1:] *= (~missing)[..., None]
    return np.concatenate([np.eye(N)[actions], scaled, missing[..., None]], axis=-1)


def fit(seed, memory, rank):
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    n = 4096
    context = np.column_stack([rng.uniform(.8, 1.12, n), rng.uniform(.14, .23, n)])
    bank = generate_bank(context)
    actions = rng.integers(N, size=(n, 8))
    measurements = bank[np.arange(n)[:, None], actions, :3] + rng.normal(size=(n, 8, 3)) * SIGMA
    data = features(actions, measurements, rng.random((n, 8)) < .15)
    x = torch.tensor(data, dtype=torch.float32)
    y = torch.tensor(bank[:, :, [0, 3]][:, None], dtype=torch.float32)
    net = Predictor(memory)
    optimizer = torch.optim.AdamW(net.parameters(), lr=.003)
    for _ in range(32):
        for ids in torch.randperm(n).split(128):
            pred = net(x[ids])
            target = y[ids].expand_as(pred)
            loss = F.mse_loss(pred, target)
            if rank:
                goal = torch.rand(len(ids), 8, 1) * .8 - .4
                def gaps(values):
                    error = (values[..., 0] - goal).abs() + WORK_COST * values[..., 1]
                    return error - error.roll(1, dims=-1)
                # Center each pair on a random offset, independent of test routes.
                loss = loss + .01 * F.binary_cross_entropy_with_logits(
                    gaps(pred) / .025, torch.sigmoid(gaps(target) / .025))
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
    return net.eval()


@torch.no_grad()
def play(net, bank, goals, noise, first, masked=False):
    n = len(goals)
    pose, observed, utility, hits = np.zeros((4, n))
    history, scores, counts = [], [], []
    for t in range(8):
        if t == 0:
            action = np.full(n, first)
        else:
            x = torch.tensor(np.stack(history, axis=1), dtype=torch.float32)
            prediction = net(x)[:, -1, :PROBE].numpy()
            displacement, work = prediction[..., 0], np.maximum(0, prediction[..., 1])
            if t % 2 == 0:
                displacement = (displacement[:, :, None] + displacement[:, None, :]).reshape(n, -1)
                work = (work[:, :, None] + work[:, None, :]).reshape(n, -1)
            error = goals[:, t // 2, None] - observed[:, None] - displacement
            loss = np.minimum((error / RADIUS)**2, 36) + WORK_COST * work
            action = loss.argmin(1)
            if t % 2 == 0:
                action //= PROBE
        result = bank[np.arange(n), action]
        measurement = result[:, :3] + noise[:, t] * SIGMA
        history.append(features(action, measurement, np.full(n, masked and t == 0)))
        pose += result[:, 0]
        observed += measurement[:, 0]
        utility -= WORK_COST * result[:, 3]
        if t % 2:
            hit = abs(pose - goals[:, t // 2]) <= RADIUS
            utility += hit
            hits += hit
            scores.append(utility.copy())
            counts.append(hits.copy())
    return np.stack(scores, 1), np.stack(counts, 1)


def evaluate():
    rng = np.random.default_rng(92404)
    n = 512
    samples = rng.random((n, 2))
    calibration = np.array([.8, .14]) + samples * [.32, .09]
    wide = np.array([.72, .11]) + samples * [.48, .15]
    worlds = dict(familiar=generate_bank(calibration), dry=generate_bank(wide),
                  mixed=mixed_bank(wide, rng.uniform(.3, 1.2, n)))
    goals = GOALS[rng.integers(len(GOALS), size=n)]
    noise = rng.normal(size=(n, 8, 3))
    records = {family: {} for family in worlds}
    for seed in [11, 29, 47]:
        for label, memory, rank in [("latest", False, False), ("memory", True, False),
                                    ("ranked", True, True)]:
            model = fit(seed, memory, rank)
            for family, world in worlds.items():
                args = (model, world, goals, noise)
                score, hits = play(*args, first=2)
                probe = play(*args, first=PROBE)[0]
                reduced = play(*args, first=PROBE, masked=True)[0]
                records[family].setdefault(label, []).append(np.stack([score, hits, probe-reduced]))
    report = {}
    for family, methods in records.items():
        means = {label: np.mean(runs, axis=0) for label, runs in methods.items()}
        report[family] = {}
        for label, runs in methods.items():
            score, hits, trace_gain = means[label]
            report[family][label] = dict(
                fit_utilities=[run[0].mean(0).tolist() for run in runs],
                utility=score.mean(0).tolist(), hits=hits.mean(0).tolist(),
                gain_over_latest=paired(score-means["latest"][0]),
                gain_over_memory=paired(score-means["memory"][0]),
                forced_probe_trace_gain=paired(trace_gain))
    return report


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
