"""Frozen post-pivot representation probes for the short schedule (actions C and D)."""

import argparse
import csv
from pathlib import Path
import numpy as np
import torch
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from experiment import actions, features, payoff, tensor
from model import RSSM


def collect_fresh(rl, walk, directory):
    from collect import Bench, collect

    directory.mkdir(exist_ok=True, parents=True)
    bench = Bench(rl.resolve(), walk)
    for seed in range(5000, 5032):
        collect(bench, seed, [20, 65], directory)


@torch.no_grad()
def extract(net, ckpt, directory, seeds):
    records = []
    for seed in seeds:
        with np.load(directory / f"{seed}.npz") as r:
            hist = (tensor(features(r["history"][-25:, 4:])) - ckpt["mean"]) / ckpt[
                "std"
            ]
            for support in [20, 65]:
                outcomes = []
                for action in (2, 3):
                    (i,) = np.flatnonzero(
                        (r["keys"] == [support, 1, action, 60]).all(1)
                    )
                    pose = r["pose"][i, :110]
                    angle = pose[-10:, 2] - np.deg2rad(25)
                    outcomes.append(
                        int(
                            (pose[:, 3].min() >= 0.5)
                            and np.linalg.norm(
                                pose[-10:, :2] - [0.15, 0.04], axis=1
                            ).max()
                            <= 0.04
                            and np.abs(np.arctan2(np.sin(angle), np.cos(angle))).max()
                            <= np.deg2rad(10)
                        )
                    )
                raw = features(r["signals"][i, :25, 4:])
                early = (tensor(raw) - ckpt["mean"]) / ckpt["std"]
                cmd = tensor([0, 0, 1, 0.5]).expand(24, -1)
                # Common random numbers within a paired reset, independent of support.
                torch.manual_seed(10000 + seed)
                state, _ = net.state(net.initial.expand(24, -1), hist.expand(24, -1))
                h = net.transition(state, cmd)
                state, q = net.state(h, early.expand(24, -1))
                native = payoff(net, state, actions(60, 5)[2:4], 24).mean(0)
                records.append(
                    dict(
                        seed=seed,
                        support=support,
                        raw=raw,
                        pre=hist.numpy(),
                        posterior=q.flatten(1).mean(0).numpy(),
                        sampled=state.mean(0).numpy(),
                        native=native.numpy(),
                        outcomes=outcomes,
                    )
                )
    return records


def matrix(rows, key):
    return np.array([r[key] for r in rows])


def diagnose(args):
    torch.set_num_threads(1)
    ckpt = torch.load(args.weights, map_location="cpu", weights_only=True)
    net = RSSM().eval()
    net.load_state_dict(ckpt["model"])
    train = extract(net, ckpt, args.train, range(2000, 2032))
    test = extract(net, ckpt, args.fresh, range(5000, 5032))
    rows = []
    for key in ["pre", "raw", "posterior", "sampled"]:
        x = matrix(train, key)
        cls = make_pipeline(StandardScaler(), LogisticRegression(C=1)).fit(
            x, matrix(train, "support")
        )
        value = make_pipeline(StandardScaler(), Ridge(alpha=10)).fit(
            x, matrix(train, "outcomes")
        )
        support_preds = cls.predict(matrix(test, key))
        scores = value.predict(matrix(test, key))
        for r, p, v in zip(test, support_preds, scores):
            c, d = r["outcomes"]
            rows.append(
                dict(
                    seed=r["seed"],
                    support=r["support"],
                    features=key,
                    predicted_support=p,
                    observed_c=c,
                    observed_d=d,
                    score_c=v[0],
                    score_d=v[1],
                    chose_d=int(v[1] > v[0]),
                    success=(c, d)[int(v[1] > v[0])],
                    native_c=r["native"][0],
                    native_d=r["native"][1],
                    native_success=(c, d)[int(r["native"][1] > r["native"][0])],
                )
            )
    with args.output.open("w") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="stage", required=True)
    c = sub.add_parser("collect")
    for k in ["rl", "walk", "fresh"]:
        c.add_argument("--" + k, type=Path, required=True)
    d = sub.add_parser("evaluate")
    for k in ["train", "fresh", "weights", "output"]:
        d.add_argument("--" + k, type=Path, required=True)
    a = cli.parse_args()
    if a.stage == "collect":
        collect_fresh(a.rl, a.walk, a.fresh)
    else:
        diagnose(a)
