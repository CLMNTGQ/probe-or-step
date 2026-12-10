"""Action-conditioned prediction of ordered sensor windows in latent or observation space."""

import argparse
import copy
import csv
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

from experiment import OPTIONS, tensor


def write(path, rows):
    with path.open("w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


def load_windows(data, seeds):
    keys, windows, controls, labels = [], [], [], []
    for seed in seeds:
        with np.load(data / f"{seed}.npz") as r:
            for (s, b, a, n), seq, pose in zip(r["keys"], r["signals"], r["pose"]):
                end = 25 + n + 25
                times = [25, *range(45, 26 + n, 20), end]
                windows.append(
                    [
                        r["history"][-20:, 4:],
                        *[seq[t - 20 : t, 4:] for t in times],
                        *([seq[end - 20 : end, 4:]] if n == 60 else []),
                    ]
                )
                # With a short schedule the extra final slot is padding and excluded.
                actions = [
                    [*(seq[t - 1, 1:4] * [3, 1, 1]), (t - prev) / 25]
                    for t, prev in zip(times, [0, *times[:-1]])
                ]
                controls.append(actions + ([[0] * 4] if n == 60 else []))
                p = pose[:end]
                ph = p[-10:, 2] - np.deg2rad(25)
                labels.append(
                    (np.linalg.norm(p[-10:, :2] - [0.15, 0.04], axis=1).max() <= 0.04)
                    and np.abs(np.arctan2(np.sin(ph), np.cos(ph))).max()
                    <= np.deg2rad(10)
                    and p[:, 3].min() >= 0.5
                )
                keys.append((seed, s, b, a, n))
    return (
        np.array(keys),
        tensor(np.array(windows)),
        tensor(np.array(controls)),
        np.array(labels, int),
    )


class Predictor(nn.Module):
    def __init__(self):
        super().__init__()
        self.encode = nn.Sequential(
            nn.Flatten(),
            nn.Linear(620, 64),
            nn.LayerNorm(64),
            nn.SiLU(),
            nn.Linear(64, 24),
        )
        self.step = nn.Sequential(
            nn.Linear(28, 64), nn.LayerNorm(64), nn.SiLU(), nn.Linear(64, 24)
        )
        self.decode = nn.Linear(24, 620)

    def advance(self, z, u):
        return self.step(torch.cat([z, u], -1))


def fit(data, kind):
    keys, x, u, _ = data
    valid = torch.arange(6)[None, :] < tensor(2 + keys[:, 4] // 20)[:, None]
    before = x[:, :-1][valid]
    after = x[:, 1:][valid]
    act = u[valid]
    mean = before.mean((0, 1))
    std = before.std((0, 1)).clamp_min(0.001)
    before = (before - mean) / std
    after = (after - mean) / std
    torch.manual_seed(843)
    net = Predictor()
    target = copy.deepcopy(net.encode).requires_grad_(False)
    opt = torch.optim.AdamW(net.parameters(), lr=0.001)
    for _ in range(24):
        for i in torch.randperm(len(act)).split(256):
            z = net.encode(before[i])
            pred = net.advance(z, act[i])
            if kind == "latent":
                loss = F.mse_loss(pred, target(after[i]))
            else:
                loss = F.mse_loss(net.decode(pred), after[i].flatten(1))
            centered = z - z.mean(0)
            cov = centered.T @ centered / (len(i) - 1)
            loss = (
                loss
                + 0.5 * F.relu(1 - z.std(0)).mean()
                + 0.01 * (cov - torch.diag(cov.diag())).square().mean()
            )
            opt.zero_grad()
            loss.backward()
            opt.step()
            with torch.no_grad():
                for dst, src in zip(target.parameters(), net.encode.parameters()):
                    dst.lerp_(src, 0.02)
    return net.eval(), mean, std


def ridge(x, y):
    return make_pipeline(StandardScaler(), Ridge(alpha=10)).fit(x, y)


@torch.no_grad()
def traces(model, data, noise=0):
    net, mean, std = model
    k, x, u, y = data
    x = (x - mean) / std
    # Matched noise realization across candidate actions before the fork.
    if noise:
        for i, (seed, s, b, a, n) in enumerate(k):
            for t in [0, 1]:
                g = torch.Generator().manual_seed(
                    int(seed * 10 + (0 if t == 0 else b + 1))
                )
                x[i, t] += noise * torch.randn(x[i, t].shape, generator=g)
    observed = net.encode(x.flatten(0, 1)).reshape(len(k), 7, 24)
    end = torch.as_tensor(2 + k[:, 4] // 20)
    ix = torch.arange(len(k))
    pre = observed[:, 0]
    post = observed[:, 1]
    imagined_pre = net.advance(pre, u[:, 0])
    imagined_post = post
    past = []
    forecasts = []
    shuffled = []
    for t in range(1, 6):
        active = t < end
        imagined_pre = torch.where(
            active[:, None], net.advance(imagined_pre, u[:, t]), imagined_pre
        )
        imagined_post = torch.where(
            active[:, None], net.advance(imagined_post, u[:, t]), imagined_post
        )
        past.append(imagined_post)
        forecasts.append(((imagined_post - observed[:, t + 1]) ** 2).mean(-1))
        # Permute the continuation cyclically within the same schedule and first action.
        alt = u[:, t].clone()
        moving = t <= torch.as_tensor(k[:, 4] // 20)
        alt[moving, :3] = tensor(OPTIONS[(k[moving.numpy(), 3] + 1) % 5] * [3, 1, 1])
        prev = post if t == 1 else shuffled[-1]
        shuffled.append(torch.where(active[:, None], net.advance(prev, alt), prev))
    margin = ((shuffled[0] - observed[:, 2]) ** 2).mean() - forecasts[0].mean()
    return dict(
        pre=imagined_pre.numpy(),
        post=imagined_post.numpy(),
        fork=post.numpy(),
        actual=observed[ix, end].numpy(),
        spread=observed[:, 1].std(0).mean().item(),
        shuffle=margin.item(),
        horizons=torch.stack(past, 1).numpy(),
        observed=observed[:, 2:].numpy(),
    )


def score(reader, x):
    return reader.predict_proba(x)[:, 1]


@torch.no_grad()
def contingent_values(model, training, data, reader):
    # Empirical uncertainty in the fork observation, estimated on SSL starts only.
    net, mean, std = model

    def initial(ds):
        k, x, u, _ = ds
        ix = torch.as_tensor(np.flatnonzero((k[:, 3] == 0) & (k[:, 4] == 60)))
        a = net.encode((x[ix, 0] - mean) / std)
        pred = net.advance(a, u[ix, 0])
        real = net.encode((x[ix, 1] - mean) / std)
        return k[ix.numpy()], pred, real

    tk, pred, real = initial(training)
    keys, _, u, _ = data
    k, start, _ = initial(data)
    scores = {}
    for b in (0, 1):
        res = (real - pred)[tk[:, 2] == b]
        for seed in np.unique(k[:, 0]):
            i = np.flatnonzero((k[:, 0] == seed) & (k[:, 2] == b))[0]
            z0 = start[i : i + 1] + res
            for n in (60, 80):
                block = np.flatnonzero(
                    (keys[:, 0] == seed)
                    & (keys[:, 1] == 20)
                    & (keys[:, 2] == b)
                    & (keys[:, 4] == n)
                )
                z = z0.repeat_interleave(len(block), 0)
                for t in range(1, 2 + n // 20):
                    z = net.advance(z, u[block, t].repeat(len(z0), 1))
                scores[seed, b, n] = float(
                    score(reader, z.numpy()).reshape(len(z0), len(block)).max(1).mean()
                )
    return scores


def decisions(data, tr, reader, method, condition, rows, contingent=None):
    keys, _, _, y = data
    pre = score(reader, tr["pre"])
    post = score(reader, tr["post"])
    for seed, s, n in np.unique(keys[:, [0, 1, 4]], axis=0):
        ids = np.flatnonzero((keys[:, [0, 1, 4]] == [seed, s, n]).all(1))
        ids = ids[np.lexsort((keys[ids, 3], keys[ids, 2]))].reshape(2, 5)
        estimates = (
            pre[ids].max(1)
            if contingent is None
            else np.array([contingent[seed, b, n] for b in (0, 1)])
        )
        first = int(estimates.argmax())
        chosen = post[ids].argmax(1)
        result = y[ids[np.arange(2), chosen]]
        rows.append(
            dict(
                seed=seed,
                support=s,
                ticks=n,
                model=method,
                condition=condition,
                first=first,
                action_direct=chosen[0],
                action_probe=chosen[1],
                score_direct=estimates[0],
                score_probe=estimates[1],
                direct=result[0],
                probe=result[1],
                success=result[first],
            )
        )


def main(args):
    torch.set_num_threads(1)
    args.output.mkdir(exist_ok=True, parents=True)
    training = load_windows(args.data, range(2000, 2024))
    labeled = load_windows(args.data, range(2024, 2032))
    test = load_windows(args.test, range(6000, 6032))
    decisions_log = []
    diagnostics = []
    horizon = []
    for kind in ("latent", "observation"):
        model = fit(training, kind)
        torch.save(
            dict(net=model[0].state_dict(), mean=model[1], std=model[2]),
            args.output / f"{kind}.pt",
        )
        lt = traces(model, labeled)
        reader = make_pipeline(StandardScaler(), LogisticRegression(C=1)).fit(
            lt["actual"], labeled[-1]
        )
        # Save the fitted terminal reader as plain arrays alongside each checkpoint.
        scaler, logit = reader.steps[0][1], reader.steps[1][1]
        np.savez(
            args.output / f"{kind}-reader.npz",
            mean=scaler.mean_,
            scale=scaler.scale_,
            coef=logit.coef_,
            intercept=logit.intercept_,
        )
        for scale in [0.0, 0.5]:
            tr = traces(model, test, scale)
            condition = "clean" if scale == 0 else "sensor_noise"
            decisions(test, tr, reader, kind, condition, decisions_log)
            if scale == 0:
                contingent = contingent_values(model, training, test, reader)
                decisions(
                    test,
                    tr,
                    reader,
                    kind + "_particles",
                    condition,
                    decisions_log,
                    contingent,
                )
            diagnostics.append(
                dict(
                    model=kind,
                    condition=condition,
                    latent_std=tr["spread"],
                    shuffled_minus_correct_mse_at_04s=tr["shuffle"],
                )
            )
            if scale:
                continue
            # One frozen action-independent readout per horizon; evaluate it on measured
            # vs predicted representations at that same horizon.
            for j in range(5):
                train_mask = (
                    (labeled[0][:, 4] == 60)
                    & (labeled[0][:, 2] == 1)
                    & np.isin(labeled[0][:, 3], [2, 3])
                )
                mask = (
                    (test[0][:, 4] == 60)
                    & (test[0][:, 2] == 1)
                    & np.isin(test[0][:, 3], [2, 3])
                )
                if j >= 4:
                    continue
                probe = ridge(lt["observed"][train_mask, j], labeled[-1][train_mask])
                truth = test[-1][mask].reshape(-1, 2)
                for source, z in [
                    ("observed", tr["observed"]),
                    ("predicted", tr["horizons"]),
                ]:
                    idx = probe.predict(z[mask, j]).reshape(-1, 2).argmax(1)
                    for s in [20, 65, 40]:
                        keep = test[0][mask, 1][::2] == s
                        horizon.append(
                            dict(
                                model=kind,
                                source=source,
                                support=s,
                                seconds=[0.4, 0.8, 1.2, 1.7][j],
                                successes=int(
                                    truth[np.arange(len(idx)), idx][keep].sum()
                                ),
                                total=int(keep.sum()),
                            )
                        )
    write(args.output / "decisions.csv", decisions_log)
    write(args.output / "controls.csv", diagnostics)
    write(args.output / "horizons.csv", horizon)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ["data", "test", "output"]:
        p.add_argument("--" + key, type=Path, required=True)
    main(p.parse_args())
