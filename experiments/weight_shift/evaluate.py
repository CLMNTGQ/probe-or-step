"""Cross three equal-time gestures, two prior channels and two planning rules."""

import argparse
import json
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import torch
from scipy.special import expit, logit
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/world_model"))
from latent_prediction import Predictor

OUT = ROOT / "research/weight-shift"
D = json.loads((OUT / "design.json").read_text())
NAMES = D["gestures"]


def read(data, part):
    ds = []
    for seed in range(*D[part]):
        with np.load(data / f"{seed}.npz") as raw:
            ds.append({k: raw[k] for k in raw.files})
    return {k: np.stack([r[k] for r in ds]) for k in ds[0]}


def outcomes(ds):
    dwell = ds["dwell"]
    pos = np.linalg.norm(dwell[..., :2] - D["goal_m_deg"][:2], axis=-1).max(-1)
    angle = dwell[..., 2] - np.deg2rad(D["goal_m_deg"][2])
    yaw = np.rad2deg(np.abs(np.arctan2(np.sin(angle), np.cos(angle)))).max(-1)
    return (pos <= 0.04) & (yaw <= 10) & (ds["up"] >= 0.5)


def rms(x):
    return np.log(np.maximum(1e-8, np.sqrt(np.mean(x * x, axis=-2))))


def features(ds, model):
    x = ds["obs"][:, :, :3, -20:, :]
    raw = rms(
        np.concatenate(
            [x[..., :3], np.linalg.norm(x[..., 17:], axis=-1, keepdims=True)], -1
        )
    )
    net, mean, std = model
    with torch.no_grad():
        z = (
            net.encode((torch.from_numpy(x.copy()).reshape(-1, 20, 31) - mean) / std)
            .numpy()
            .reshape(*x.shape[:3], 24)
        )
    return {"raw": raw, "latent": z}


def classifier(x):
    return make_pipeline(
        StandardScaler(), LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto")
    ).fit(x.reshape(-1, x.shape[-1]), np.tile([0, 1], len(x)))


def cond(likelihood, q, rates):
    soft = expit(likelihood + logit(np.clip(float(q), 1e-8, 1 - 1e-8)))
    return (1 - soft[..., None]) * rates[0] + soft[..., None] * rates[1]


def choose(scen, actual, q, rates):
    # Anticipated observations are stratified by support and are separate from payoff fitting.
    prob = cond(scen, q, rates)
    w = np.tile([1 - q, q], len(scen)) / len(scen)
    flat = prob.reshape(-1, 5)
    commit = np.array([1 - q, q]) @ rates
    return (
        commit.max(),
        w @ flat.max(1),
        commit.argmax(),
        cond(actual, q, rates).argmax(),
    )


def evaluate(fit, sc, ds, model, preview, data, part):
    fitx = features(fit, model)
    sx = features(sc, model)
    tx = features(ds, model)
    y = outcomes(ds)
    base = outcomes(fit)
    rates = (1 + base.sum(0)) / (2 + len(base))
    preview_clf = classifier(fitx["raw"][:, :, 0])
    rows = []
    for name in ["latent", "raw"]:
        clfs = [classifier(fitx[name][:, :, b]) for b in range(3)]

        def likelihoods(x):
            return np.stack(
                [
                    m.decision_function(x[:, :, b].reshape(-1, x.shape[-1])).reshape(
                        len(x), 2
                    )
                    for b, m in enumerate(clfs)
                ],
                -1,
            )

        sim = likelihoods(sx[name])
        measured = likelihoods(tx[name])
        for i, seed in enumerate(range(*D[part])):
            with np.load(preview / f"preview-{D[part + '_preview'][0] + i}.npz") as r:
                prior = preview_clf.predict_proba(rms(r["signals"]))[:, 1]
            for s in (0, 1):
                for channel, q in [("masked", 0.5), ("matched", float(prior[s]))]:
                    branch = [
                        choose(sim[:, :, b], measured[i, s, b], q, rates[:, b])
                        for b in range(3)
                    ]
                    values = np.array(branch)
                    choices = values[:, 3].astype(int)
                    result = y[i, s, np.arange(3), choices].astype(int)
                    for rule in (0, 1):
                        b = int(values[:, rule].argmax())
                        row = dict(
                            seed=seed,
                            support=[20, 65][s],
                            model=name,
                            channel=channel,
                            prior=q,
                            anticipate=rule,
                            first=NAMES[b],
                            action=choices[b],
                            success=result[b],
                        )
                        for j, g in enumerate(NAMES):
                            row.update(
                                {
                                    g: result[j],
                                    g + "_score": values[j, rule],
                                    g + "_action": choices[j],
                                    g + "_blind": int(y[i, s, j, int(values[j, 2])]),
                                    g + "_id": int((measured[i, s, j] > 0) == s),
                                }
                            )
                        rows.append(row)
    return pd.DataFrame(rows)


def mechanics(ds, part):
    f = ds["normal"]
    forces = f.sum(-1)
    # Share of total normal impulse over the 25 equal-duration samples.
    share = f[..., 0].sum(-1) / forces.sum(-1)
    fraction = np.divide(
        f[..., 0], forces, out=np.full(forces.shape, np.nan), where=forces > 1e-8
    )
    rows = []
    for i, seed in enumerate(range(*D[part])):
        for j, s in enumerate([20, 65]):
            for b, g in enumerate(NAMES + ["zero"]):
                p = ds["pose"][i, j, b]
                rows.append(
                    dict(
                        seed=seed,
                        support=s,
                        gesture=g,
                        x_cm=100 * p[-1, 0],
                        y_cm=100 * p[-1, 1],
                        travel_cm=100 * np.linalg.norm(p[-1, :2]),
                        yaw_deg=np.rad2deg(p[-1, 2]),
                        left_share=share[i, j, b],
                        share_minus_zero=share[i, j, b] - share[i, j, 3],
                        rms_share_change=np.sqrt(
                            np.nanmean((fraction[i, j, b] - fraction[i, j, 3]) ** 2)
                        ),
                        upright_min=p[:, 3].min(),
                    )
                )
    return pd.DataFrame(rows)


def summarize(df, development):
    rows = []
    effects = []
    for m in ["latent", "raw"]:
        for ch in ["masked", "matched"]:
            a = df.query("model==@m and channel==@ch and anticipate==1").set_index(
                ["seed", "support"]
            )
            c = df.query("model==@m and channel==@ch and anticipate==0").set_index(
                ["seed", "support"]
            )
            dev = development.query("model==@m and channel==@ch and anticipate==1")
            heuristic = dev[NAMES].mean().idxmax()
            rows.append(
                dict(
                    model=m,
                    channel=ch,
                    n=len(a),
                    switches=(a["first"] != c["first"]).sum(),
                    switched_to_lateral=(
                        (a["first"] != c["first"]) & (a["first"] == "lateral")
                    ).sum(),
                    anticipate=a.success.sum(),
                    commit=c.success.sum(),
                    heuristic=heuristic,
                    heuristic_success=a[heuristic].sum(),
                    **{"choose_" + g: (a["first"] == g).sum() for g in NAMES},
                )
            )
            for label, diff in [
                ("anticipation", a.success - c.success),
                ("vs_heuristic", a.success - a[heuristic]),
                *[(g + "_feedback", a[g] - a[g + "_blind"]) for g in NAMES],
            ]:
                vals = diff.groupby("seed").mean().to_numpy()
                ci = np.quantile(
                    np.random.default_rng(1941).choice(vals, (5000, len(vals))).mean(1),
                    [0.025, 0.975],
                )
                effects.append(
                    dict(
                        model=m,
                        channel=ch,
                        contrast=label,
                        estimate=vals.mean(),
                        ci_low=ci[0],
                        ci_high=ci[1],
                    )
                )
        sub = df[df.model == m].pivot(
            index=["seed", "support"],
            columns=["channel", "anticipate"],
            values="success",
        )
        diff = (sub["matched", 1] - sub["matched", 0]) - (
            sub["masked", 1] - sub["masked", 0]
        )
        vals = diff.groupby("seed").mean().to_numpy()
        ci = np.quantile(
            np.random.default_rng(1941).choice(vals, (5000, len(vals))).mean(1),
            [0.025, 0.975],
        )
        effects.append(
            dict(
                model=m,
                channel="matched-minus-masked",
                contrast="interaction",
                estimate=vals.mean(),
                ci_low=ci[0],
                ci_high=ci[1],
            )
        )
    return pd.DataFrame(rows), pd.DataFrame(effects)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--preview", type=Path, required=True)
    p.add_argument("--part", choices=["development", "test"], required=True)
    a = p.parse_args()
    torch.set_num_threads(1)
    ck = torch.load(ROOT / "research/latent-prediction/latent.pt", weights_only=True)
    net = Predictor().eval()
    net.load_state_dict(ck["net"])
    fit = read(a.data, "fit")
    sc = read(a.data, "scenarios")
    ds = read(a.data, a.part)
    df = evaluate(fit, sc, ds, (net, ck["mean"], ck["std"]), a.preview, a.data, a.part)
    df.to_csv(OUT / f"{a.part}-decisions.csv", index=False)
    dev = pd.read_csv(OUT / "development-decisions.csv")
    rows, effects = summarize(df, dev)
    rows.to_csv(OUT / f"{a.part}-summary.csv", index=False)
    effects.to_csv(OUT / f"{a.part}-effects.csv", index=False)
    mechanics(ds, a.part).to_csv(OUT / f"{a.part}-mechanics.csv", index=False)
