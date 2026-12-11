"""Estimate the pre-action benefit of probing by scoring joint terminal dwell futures."""

import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from sklearn.linear_model import Ridge
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from latent_prediction import Predictor, load_windows, traces

ROOT = Path(__file__).resolve().parents[2]
DESIGN = json.loads((ROOT / "research/geometry-probe/design.json").read_text())


def dataset(directory, split, model):
    seeds = range(*DESIGN[split])
    ds = load_windows(directory, seeds)
    k, x, _, _ = ds
    physical = []
    for seed in seeds:
        with np.load(directory / f"{seed}.npz") as r:
            for (_, _, _, n), pose in zip(r["keys"], r["pose"]):
                p = pose[: 50 + n]
                physical.append(np.r_[p[-10:, :3].flatten(), p[:, 3].min()])
    outputs = np.asarray(physical)
    rep = traces(model, ds)
    latent = rep["post"]
    # Ordered fork window (identical for all continuations of a first movement).
    direct = x[:, 1].numpy().reshape(len(k), -1)
    return dict(
        k=k, physical=outputs, direct=direct, latent=latent, fork_only=rep["fork"]
    )


def metrics(y, goal):
    xy = y[..., :30].reshape(*y.shape[:-1], 10, 3)
    pe = np.linalg.norm(xy[..., :2] - goal[:2], axis=-1).max(-1)
    a = xy[..., 2] - np.deg2rad(goal[2])
    he = np.rad2deg(np.abs(np.arctan2(np.sin(a), np.cos(a)))).max(-1)
    ok = (pe <= goal[3]) & (he <= goal[4]) & (y[..., 30] >= 0.5)
    return pe, he, ok


def group(ds, b, a, n):
    return (ds["k"][:, 2:] == [b, a, n]).all(1)


def forecast_geometry(fit, cal, scenarios, test, kind):
    # Models per command have identical support, label and action information.
    # Split residual vectors by calibration seed, not individual rows.
    pred = {}
    errors = []
    for b in (0, 1):
        for n in (60, 80):
            for a in range(5):
                m = group(fit, b, a, n)
                reg = make_pipeline(StandardScaler(), Ridge(alpha=DESIGN["alpha"])).fit(
                    fit[kind][m], fit["physical"][m]
                )
                c = group(cal, b, a, n)
                residual = cal["physical"][c] - reg.predict(cal[kind][c])
                folds = cal["k"][c, 0] % 2
                for name, ds in [("scenario", scenarios), ("test", test)]:
                    ix = group(ds, b, a, n)
                    center = reg.predict(ds[kind][ix])
                    pred[name, b, a, n] = [
                        center[:, None, :] + residual[folds == fold][None, :, :]
                        for fold in (0, 1)
                    ]
                    if name == "test":
                        diff = (center[:, :30] - ds["physical"][ix, :30]).reshape(
                            -1, 10, 3
                        )
                        for s in np.unique(ds["k"][ix, 1]):
                            v = diff[ds["k"][ix, 1] == s]
                            errors.append(
                                dict(
                                    model=kind,
                                    support=s,
                                    branch=b,
                                    action=a,
                                    ticks=n,
                                    xy_rmse_cm=100
                                    * np.sqrt(
                                        np.mean(np.sum(v[:, :, :2] ** 2, axis=-1))
                                    ),
                                    yaw_rmse_deg=np.rad2deg(
                                        np.sqrt(np.mean(v[:, :, 2] ** 2))
                                    ),
                                )
                            )
    return pred, errors


def geometry_scores(pred, goal, b, n):
    def scores(name, fold):
        return np.stack(
            [metrics(pred[name, b, a, n][fold], goal)[2].mean(1) for a in range(5)], 1
        )

    imagined = scores("scenario", 0)
    independent = scores("scenario", 1)
    blind = imagined.mean(0).argmax()
    contingent = imagined.argmax(1)
    return (
        independent[:, blind].mean(),
        independent[np.arange(len(contingent)), contingent].mean(),
        blind,
        scores("test", 0).argmax(1),
    )


def classical_scores(fit, cal, scenario, test, goal, b, n):
    def signals(ds):
        x = ds["direct"][group(ds, b, 0, n)].reshape(-1, 20, 31)
        feat = np.concatenate(
            [x[:, :, :3], np.linalg.norm(x[:, :, 17:], axis=2, keepdims=True)], 2
        )
        return np.log(np.maximum(1e-8, np.sqrt((feat**2).mean(1))))

    label = np.concatenate([d["k"][group(d, b, 0, n), 1] for d in (fit, cal)])
    classifier = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto").fit(
        np.concatenate([signals(fit), signals(cal)]), label
    )
    rates = []
    for a in range(5):
        y = np.concatenate(
            [metrics(d["physical"][group(d, b, a, n)], goal)[2] for d in (fit, cal)]
        )
        rates.append(
            [
                (1 + y[label == s].sum()) / (2 + (label == s).sum())
                for s in classifier.classes_
            ]
        )
    rates = np.array(rates).T
    blind = rates.mean(0).argmax()
    val = classifier.predict_proba(signals(scenario)) @ rates
    choices = (classifier.predict_proba(signals(test)) @ rates).argmax(1)
    return rates.mean(0)[blind], val.max(1).mean(), blind, choices


def evaluate(fit, cal, scenario, test, preds):
    rows = []
    for goal_name, goal in DESIGN["goals"].items():
        for n in (60, 80):
            k = test["k"][group(test, 0, 0, n), :2]
            truth = np.stack(
                [
                    [
                        metrics(test["physical"][group(test, b, a, n)], goal)[2]
                        for a in range(5)
                    ]
                    for b in (0, 1)
                ]
            )
            for method in ("direct", "latent", "fork_only", "bayesian"):
                bs = [
                    classical_scores(fit, cal, scenario, test, goal, b, n)
                    if method == "bayesian"
                    else geometry_scores(preds[method], goal, b, n)
                    for b in (0, 1)
                ]
                for adaptive in (False, True):
                    forecasts = [v[int(adaptive)] for v in bs]
                    branch = int(forecasts[1] > forecasts[0])
                    for j, (seed, s) in enumerate(k):
                        ac = [int(v[3][j] if adaptive else v[2]) for v in bs]
                        d, p = (int(truth[b, ac[b], j]) for b in (0, 1))
                        rows.append(
                            dict(
                                goal=goal_name,
                                ticks=n,
                                model=method,
                                adaptive=int(adaptive),
                                seed=seed,
                                support=s,
                                p_direct=forecasts[0],
                                p_probe=forecasts[1],
                                first=branch,
                                action_direct=ac[0],
                                action_probe=ac[1],
                                direct=d,
                                probe=p,
                                success=(d, p)[branch],
                            )
                        )
    return pd.DataFrame(rows)


def audit(data, out):
    old = pd.read_csv(ROOT / "research/reader-transfer/decisions.csv")
    old = old[
        (old.support == 40)
        & (old.encoder == "latent")
        & (old.fit_pre == "predicted")
        & (old.fit_post == "predicted")
    ].set_index(["seed", "ticks"])
    rows = []
    ceilings = []
    for seed in range(*DESIGN["audit"]):
        with np.load(data / f"{seed}.npz") as r:
            for n in (60, 80):
                actual = old.loc[seed, n]
                ok = np.zeros((2, 5), bool)
                for (s, b, a, t), pose in zip(r["keys"], r["pose"]):
                    if t != n or s != 40:
                        continue
                    p = pose[: 50 + t]
                    pe, he, ok[b, a] = metrics(
                        np.r_[p[-10:, :3].flatten(), p[:, 3].min()],
                        DESIGN["goals"]["primary"],
                    )
                    rows.append(
                        dict(
                            seed=seed,
                            ticks=n,
                            branch=b,
                            action=a,
                            dwell_xy_cm=100 * pe,
                            dwell_yaw_deg=he,
                            ok=int(ok[b, a]),
                        )
                    )
                success = int(ok[int(actual["first"]), int(actual["action"])])
                assert success == actual.success
                ceilings.append(
                    dict(
                        seed=seed,
                        ticks=n,
                        success=success,
                        selected_branch_ceiling=int(ok[int(actual["first"])].any()),
                        menu_ceiling=int(ok.any()),
                    )
                )
    pd.DataFrame(rows).to_csv(out / "oracle-matrix.csv", index=False)
    pd.DataFrame(ceilings).to_csv(out / "oracle-ceilings.csv", index=False)


def summarize(df, out):
    df = df.assign(
        gain=df.probe - df.direct,
        p_gain=df.p_probe - df.p_direct,
        support_group=np.where(
            df.support.isin(DESIGN["known"]), "known", "interpolated"
        ),
    )
    summary = df.groupby(["goal", "support_group", "ticks", "model", "adaptive"]).agg(
        episodes=("success", "size"),
        successes=("success", "sum"),
        probe_choices=("first", "sum"),
        observed_gain=("gain", "mean"),
        forecast_gain=("p_gain", "mean"),
    )
    summary.to_csv(out / "summary.csv")
    rng = np.random.default_rng(DESIGN["bootstrap_seed"])
    rows = []
    for goal, block in df.groupby("goal"):
        v = block.pivot(
            index=["seed", "support", "ticks"],
            columns=["model", "adaptive"],
            values="success",
        )
        for label, x in [
            ("latent_minus_direct", v["latent", 1] - v["direct", 1]),
            ("latent_minus_bayes", v["latent", 1] - v["bayesian", 1]),
            ("latent_minus_fork_only", v["latent", 1] - v["fork_only", 1]),
            *[
                (m + "_feedback", v[m, 1] - v[m, 0])
                for m in ["latent", "direct", "bayesian"]
            ],
        ]:
            paired = x.groupby("seed").mean().to_numpy()
            ci = np.quantile(
                rng.choice(paired, (5000, len(paired))).mean(1), [0.025, 0.975]
            )
            rows.append(
                dict(
                    goal=goal,
                    contrast=label,
                    estimate=paired.mean(),
                    ci_low=ci[0],
                    ci_high=ci[1],
                )
            )
    pd.DataFrame(rows).to_csv(out / "contrasts.csv", index=False)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    args = p.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    torch.set_num_threads(1)
    audit(args.data, args.out)
    ck = torch.load(ROOT / "research/latent-prediction/latent.pt", weights_only=True)
    net = Predictor().eval()
    net.load_state_dict(ck["net"])
    datasets = [
        dataset(args.data, s, (net, ck["mean"], ck["std"]))
        for s in ("fit", "residual_calibration", "unlabeled_forks", "test")
    ]
    preds = {}
    errors = []
    for name in ["latent", "direct", "fork_only"]:
        preds[name], err = forecast_geometry(*datasets, name)
        errors.extend(err)
    df = evaluate(*datasets, preds)
    df.to_csv(args.out / "decisions.csv", index=False)
    pd.DataFrame(errors).to_csv(args.out / "geometry-error.csv", index=False)
    summarize(df, args.out)
