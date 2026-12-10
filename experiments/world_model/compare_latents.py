"""Re-evaluate frozen RSSM and simple references on exactly the V2 test starts."""

import argparse
from pathlib import Path
import numpy as np
import torch
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from experiment import run, read, D, tensor
from model import RSSM
from latent_prediction import write


@torch.no_grad()
def extract(data, split, net, ck):
    x, u, y, k, _ = read(data, split)
    x = (tensor(x) - ck["mean"]) / ck["std"]
    measured = []
    predicted = []
    fork = []
    native = []
    filtered = []
    for i in range(len(k)):
        # Common random numbers across candidates sharing the same start.
        torch.manual_seed(139 + int(k[i, 0]))
        h = net.initial.expand(24, -1)
        for t in (0, 1):
            st, q = net.state(h, x[i, t].expand(24, -1))
            h = net.transition(st, tensor(u[i, t]).expand(24, -1))
        fork.append(q.flatten(1).mean(0).numpy())
        prior, p = net.state(h)
        post, q = net.state(h, x[i, 2].expand(24, -1))
        measured.append(torch.cat([h, q.flatten(1)], 1).mean(0).numpy())
        predicted.append(torch.cat([h, p.flatten(1)], 1).mean(0).numpy())
        native.append(net.success(prior).sigmoid().mean().item())
        filtered.append(net.success(post).sigmoid().mean().item())
    return k, y, *map(np.array, (fork, measured, predicted, native, filtered))


def reg(x, y):
    return make_pipeline(StandardScaler(), Ridge(alpha=10)).fit(x, y)


def compare(args):
    torch.set_num_threads(1)
    D["test"] = [6000, 6032]
    # The joint directory contains original train files + fresh test files.
    run(args.data, args.output, 5)
    net = RSSM().eval()
    ck = torch.load(args.output / "rssm.pt", weights_only=True)
    net.load_state_dict(ck["model"])
    k, y, f, m, _, _, _ = extract(args.data, "train", net, ck)
    kt, yt, ft, mt, pt, prior, post = extract(args.data, "test", net, ck)
    train = (k[:, 2] == 1) & (k[:, 4] == 60) & np.isin(k[:, 3], [2, 3])
    test = (kt[:, 2] == 1) & (kt[:, 4] == 60) & np.isin(kt[:, 3], [2, 3])
    reader = reg(m[train], y[train])
    direct = reg(f[train][::2], y[train].reshape(-1, 2))
    scores = {
        "observed_linear": reader.predict(mt[test]),
        "predicted_linear": reader.predict(pt[test]),
        "observed_native": post[test],
        "predicted_native": prior[test],
        "direct_fork_readout": direct.predict(ft[test][::2]).flatten(),
    }
    keys = kt[test][::2]
    outcomes = yt[test].reshape(-1, 2)
    rows = []
    for name, val in scores.items():
        val = val.reshape(-1, 2)
        for key, pair, target in zip(keys, val, outcomes):
            rows.append(
                dict(
                    seed=key[0],
                    support=key[1],
                    method=name,
                    score_c=pair[0],
                    score_d=pair[1],
                    success=target[pair.argmax()],
                )
            )
    write(args.output / "rssm-terminal.csv", rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    compare(p.parse_args())
