"""Fit on development partitions and evaluate frozen policies on paired test starts."""

import argparse
import csv
import json
from pathlib import Path
import numpy as np
from scipy.special import softmax
from scipy.stats import multivariate_normal
import torch
from model import RSSM, H

D = json.loads(Path(__file__).with_name("design.json").read_text())
OPTIONS = np.asarray(D["continuations"])
METHODS = ["always_direct", "table", "bayes", "rssm_blind", "rssm_feedback"]


def features(seq):
    return np.r_[seq.mean(0), seq.std(0)]


def read(data, part):
    xs, acts, ys, keys, gyro = [], [], [], [], []
    for seed in range(*D[part]):
        with np.load(data / f"{seed}.npz") as r:
            hist = features(r["history"][-25:, 4:])
            for k, seq, pose in zip(r["keys"], r["signals"], r["pose"]):
                support, b, a, n = k
                seq = seq[np.isfinite(seq[:, 0])]
                pose = pose[: len(seq)]
                early = seq[:25, 4:]
                gyro.append(
                    np.log(
                        np.maximum(
                            1e-8,
                            np.sqrt(
                                np.mean(
                                    np.column_stack(
                                        (
                                            early[:, :3],
                                            np.linalg.norm(early[:, 17:], axis=1),
                                        )
                                    )
                                    ** 2,
                                    axis=0,
                                )
                            ),
                        )
                    )
                )
                xs.append([hist, features(early), features(seq[25:, 4:])])
                acts.append([[*seq[0, 1:4], 0.5], [*OPTIONS[a], n / 50]])
                g = D["goal"]
                tol = D["tolerance"]
                ang = pose[-10:, 2] - np.deg2rad(g[2])
                ys.append(
                    np.linalg.norm(pose[-10:, :2] - g[:2], axis=1).max() <= tol[0]
                    and np.abs(np.arctan2(np.sin(ang), np.cos(ang))).max()
                    <= np.deg2rad(tol[1])
                    and pose[:, 3].min() >= 0.5
                )
                keys.append((seed, support, b, a, n))
    return np.array(xs), np.array(acts), np.array(ys), np.array(keys), np.array(gyro)


def tensor(x):
    return torch.as_tensor(x, dtype=torch.float32)


def fit(data, out):
    torch.manual_seed(D["fit_seed"])
    x, u, y, _, _ = read(data, "train")
    vx, vu, vy, _, _ = read(data, "development")
    mean, std = x.mean((0, 1)), x.std((0, 1)).clip(0.0001)
    x, u, y = tensor((x - mean) / std), tensor(u), tensor(y)
    vx, vu, vy = tensor((vx - mean) / std), tensor(vu), tensor(vy)
    net = RSSM()
    opt = torch.optim.AdamW(net.parameters(), lr=0.002)
    best = float("inf")
    for epoch in range(D["epochs"]):
        for idx in torch.randperm(len(x)).split(128):
            loss = net.loss(x[idx], u[idx], y[idx])
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(), 5)
            opt.step()
        with torch.no_grad(), torch.random.fork_rng():
            torch.manual_seed(139)
            val = net.loss(vx, vu, vy).item()
        if val < best:
            best = val
            torch.save(
                dict(
                    model=net.state_dict(),
                    mean=tensor(mean),
                    std=tensor(std),
                    epoch=epoch + 1,
                    validation_loss=val,
                ),
                out / "rssm.pt",
            )


def actions(ticks, count):
    return tensor(np.column_stack((OPTIONS[:count], np.full(count, ticks / 50))))


def payoff(net, state, options, draws):
    # Independent categorical terminal samples for every candidate.
    k = len(options)
    h = net.transition(state.repeat_interleave(k, 0), options.repeat(len(state), 1))
    s, _ = net.state(h.repeat_interleave(draws, 0))
    return net.success(s).sigmoid().reshape(len(state), k, draws).mean(-1)


@torch.no_grad()
def imagine(net, hist, cmd, opts):
    draws = D["imagination_draws"]
    init, _ = net.state(net.initial.expand(draws, -1), hist.expand(draws, -1))
    h = net.transition(init, cmd.expand(draws, -1))
    true_fork, _ = net.state(h)
    # The selector sees a predicted observation, never the generator's hidden draw.
    obs = net.decoder(true_fork)
    filtered, _ = net.state(h, obs)
    values = payoff(net, filtered, opts, draws)
    adaptive = values.argmax(1)
    blind = values.mean(0).argmax().expand(draws)
    independent = payoff(net, true_fork, opts, draws)
    return [
        independent.gather(1, idx[:, None]).mean().item() for idx in (blind, adaptive)
    ], int(blind[0])


@torch.no_grad()
def observed_action(net, hist, early, cmd, opts):
    n = D["imagination_draws"]
    init, _ = net.state(net.initial.expand(n, -1), hist.expand(n, -1))
    h = net.transition(init, cmd.expand(n, -1))
    s, _ = net.state(h, early.expand(n, -1))
    return int(payoff(net, s, opts, n).mean(0).argmax())


def run(data, out, count):
    saved = torch.load(out / "rssm.pt", map_location="cpu", weights_only=True)
    net = RSSM()
    net.load_state_dict(saved["model"])
    net.eval()
    torch.manual_seed(617)
    _, _, train_y, tk, tg = read(data, "train")
    test_x, tu, test_y, keys, g = read(data, "test")
    obs = (tensor(test_x) - saved["mean"]) / saved["std"]
    index = {tuple(key): i for i, key in enumerate(keys)}
    rng = np.random.default_rng(42)
    policies = {}
    for b in (0, 1):
        likelihood = []
        for support in D["train_support_ms"]:
            v = tg[
                (tk[:, 1] == support)
                & (tk[:, 2] == b)
                & (tk[:, 3] == 0)
                & (tk[:, 4] == 80)
            ]
            cov = np.cov(v.T)
            likelihood.append(
                multivariate_normal(
                    v.mean(0),
                    0.8 * cov + 0.2 * np.diag(cov.diagonal()) + 1e-5 * np.eye(4),
                )
            )

        def posterior(v):
            return softmax(
                np.stack([m.logpdf(v) for m in likelihood], axis=-1), axis=-1
            )

        future = posterior(
            np.concatenate([m.rvs(2048, random_state=rng) for m in likelihood])
        )
        for n in D["motion_ticks"]:
            rates = np.array(
                [
                    [
                        (1 + train_y[(tk[:, 1:] == [s, b, a, n]).all(1)].sum())
                        / (2 + len(range(*D["train"])))
                        for a in range(count)
                    ]
                    for s in D["train_support_ms"]
                ]
            )
            policies[b, n] = rates, posterior(g), float((future @ rates).max(1).mean())
    results = []
    for seed in range(*D["test"]):
        for n in D["motion_ticks"]:
            opts = actions(n, count)
            forecasts = {m: [] for m in METHODS}
            fixed = []
            # Shared pre-fork history on all supports. Freeze forecasts before reading early sensors.
            for b in (0, 1):
                i = index[seed, 20, b, 0, n]
                rates, _, bayes = policies[b, n]
                scores, idx = imagine(net, obs[i, 0], tensor(tu[i, 0]), opts)
                fixed.append(idx)
                for m, val in zip(
                    METHODS, [rates.mean(0).max(), rates.mean(0).max(), bayes, *scores]
                ):
                    forecasts[m].append(float(val))
            for s in D["test_support_ms"]:
                choices = {}
                for b in (0, 1):
                    i = index[seed, s, b, 0, n]
                    rates, post, _ = policies[b, n]
                    table = int(rates.mean(0).argmax())
                    choices[b] = [
                        table,
                        table,
                        int((post[i] @ rates).argmax()),
                        fixed[b],
                        observed_action(
                            net, obs[i, 0], obs[i, 1], tensor(tu[i, 0]), opts
                        ),
                    ]
                for j, m in enumerate(METHODS):
                    vd, vp = forecasts[m]
                    branch = int(m != "always_direct" and vp > vd)
                    ids = [choices[b][j] for b in (0, 1)]
                    d, p = [int(test_y[index[seed, s, b, ids[b], n]]) for b in (0, 1)]
                    results.append(
                        dict(
                            seed=seed,
                            support_ms=s,
                            motion_ticks=n,
                            method=m,
                            p_direct=vd,
                            p_probe=vp,
                            action_direct=ids[0],
                            action_probe=ids[1],
                            direct=d,
                            probe=p,
                            chose_probe=branch,
                            success=[d, p][branch],
                        )
                    )
    with (out / f"paired-decisions-{count}.csv").open("w") as f:
        writer = csv.DictWriter(f, fieldnames=results[0])
        writer.writeheader()
        writer.writerows(results)
    summaries = []
    for group, supports in [("familiar", [20, 65]), ("novel", [40])]:
        for n in D["motion_ticks"]:
            for m in METHODS:
                rows = [
                    r
                    for r in results
                    if r["support_ms"] in supports
                    and r["method"] == m
                    and r["motion_ticks"] == n
                ]
                pred = np.array([r["p_probe"] - r["p_direct"] for r in rows])
                diff = np.array([r["probe"] - r["direct"] for r in rows])
                seeds = diff.reshape(-1, len(supports)).mean(1)
                boot = (
                    np.random.default_rng(193).choice(seeds, (5000, len(seeds))).mean(1)
                )
                summaries.append(
                    dict(
                        group=group,
                        motion_ticks=n,
                        method=m,
                        episodes=len(rows),
                        predicted_gain=pred.mean(),
                        observed_gain=diff.mean(),
                        ci_low=np.quantile(boot, 0.025),
                        ci_high=np.quantile(boot, 0.975),
                        probe_choices=sum(r["chose_probe"] for r in rows),
                        successes=sum(r["success"] for r in rows),
                    )
                )
    with (out / f"summary-{count}.csv").open("w") as f:
        writer = csv.DictWriter(f, fieldnames=summaries[0])
        writer.writeheader()
        writer.writerows(summaries)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("stage", choices=["fit", "evaluate"])
    cli.add_argument("data", type=Path)
    cli.add_argument("out", type=Path)
    args = cli.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    torch.set_num_threads(1)
    if args.stage == "fit":
        fit(args.data, args.out)
    else:
        for count in (3, len(OPTIONS)):
            run(args.data, args.out, count)
