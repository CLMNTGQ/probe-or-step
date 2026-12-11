"""Audit the V3 intermediate-support failures with frozen per-stage diagnostics."""

from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import torch
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from geometry_probe import ROOT, DESIGN
from latent_prediction import load_windows, traces, Predictor


def reader(x, y):
    return make_pipeline(StandardScaler(), LogisticRegression(C=1)).fit(x, y)


def run(args):
    torch.set_num_threads(1)
    ck = torch.load(ROOT / "research/latent-prediction/latent.pt", weights_only=True)
    net = Predictor().eval()
    net.load_state_dict(ck["net"])
    model = (net, ck["mean"], ck["std"])
    train = load_windows(args.data, range(*DESIGN["fit"]))
    audit = load_windows(args.data, range(*DESIGN["audit"]))
    tr = traces(model, train)
    te = traces(model, audit)
    k = audit[0]
    matrix = pd.read_csv(args.out / "oracle-matrix.csv")
    keys = pd.MultiIndex.from_arrays(
        k[:, [0, 4, 2, 3]].T, names=["seed", "ticks", "branch", "action"]
    )
    native = pd.DataFrame(index=keys)
    for stage in ["pre", "post"]:
        native["score_" + stage] = reader(tr[stage], train[-1]).predict_proba(
            te[stage]
        )[:, 1]
    matrix = matrix.set_index(keys.names).join(native, validate="one_to_one")
    assert not matrix.isna().any().any()
    matrix.to_csv(args.out / "oracle-matrix.csv")
    old = pd.read_csv(ROOT / "research/reader-transfer/decisions.csv")
    old = old[
        (old.support == 40)
        & (old.encoder == "latent")
        & (old.fit_pre == "predicted")
        & (old.fit_post == "predicted")
    ]
    for r in old.itertuples():
        v = matrix.loc[(r.seed, r.ticks)].sort_index()
        assert tuple(v.score_post.to_numpy().reshape(2, 5).argmax(1)) == (
            r.direct_action,
            r.probe_action,
        )
    rows = []
    for ticks in [60, 80]:
        trainmask = train[0][:, 4] == ticks
        mask = k[:, 4] == ticks
        for j, t in enumerate([*0.4 * np.arange(1, 1 + ticks // 20), ticks / 50 + 0.5]):
            m = reader(tr["observed"][trainmask, j], train[-1][trainmask])
            for typ in ["observed", "horizons"]:
                probs = m.predict_proba(te[typ][mask, j])[:, 1].reshape(-1, 5)
                for key, sc, targets in zip(
                    k[mask][::5], probs, audit[-1][mask].reshape(-1, 5)
                ):
                    rows.append(
                        dict(
                            seed=key[0],
                            branch=key[2],
                            ticks=ticks,
                            seconds=t,
                            source=typ,
                            chosen=sc.argmax(),
                            success=targets[sc.argmax()],
                            reachable=targets.max(),
                        )
                    )
    pd.DataFrame(rows).to_csv(args.out / "audit-horizons.csv", index=False)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    run(p.parse_args())
