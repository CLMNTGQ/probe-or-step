"""Cross preview information, forecast rule and execution on identical physical branches."""

import argparse
from pathlib import Path
import json
import numpy as np
import pandas as pd
import torch
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from geometry_probe import ROOT, DESIGN, dataset, forecast_geometry, group, metrics
from latent_prediction import Predictor

OUT = ROOT / "research/prior-intervention"
PLAN = json.loads((OUT / "design.json").read_text())


def fork_features(ds, b, n):
    x = ds["direct"][group(ds, b, 0, n)].reshape(-1, 20, 31)
    signals = np.concatenate(
        [x[:, :, :3], np.linalg.norm(x[:, :, 17:], axis=2, keepdims=True)], 2
    )
    return log_rms(signals)


def log_rms(x):
    return np.log(np.maximum(1e-8, np.sqrt(np.mean(x * x, axis=-2))))


def make_components(fit, cal, scenario, test, pred, b, n):
    goal = PLAN["goal"]
    labels = np.concatenate([d["k"][group(d, b, 0, n), 1] for d in (fit, cal)])
    classifier = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto").fit(
        np.concatenate([fork_features(d, b, n) for d in (fit, cal)]), labels
    )
    rates = []
    for a in range(5):
        y = np.concatenate(
            [metrics(d["physical"][group(d, b, a, n)], goal)[2] for d in (fit, cal)]
        )
        rates.append(
            [
                (1 + y[labels == s].sum()) / (2 + (labels == s).sum())
                for s in PLAN["supports_ms"]
            ]
        )

    def values(split, fold):
        return np.stack(
            [metrics(pred[split, b, a, n][fold], goal)[2].mean(1) for a in range(5)], 1
        )

    return dict(
        classifier=classifier,
        rates=np.array(rates).T,
        scenario_soft=scenario["k"][group(scenario, b, 0, n), 1] == 65,
        logit_s=classifier.decision_function(fork_features(scenario, b, n)),
        logit_t=classifier.decision_function(fork_features(test, b, n)),
        learn=values("scenario", 0),
        value=values("scenario", 1),
        actual=values("test", 0),
    )


def bayes_values(logits, q, rates):
    log_odds = logits + np.log(q) - np.log1p(-q)
    soft = 1 / (1 + np.exp(-np.clip(log_odds, -700, 700)))
    return (1 - soft[:, None]) * rates[0] + soft[:, None] * rates[1]


def plan(c, q, method, j):
    weights = np.where(c["scenario_soft"], q, 1 - q)
    weights = weights / weights.sum()
    if method == "geometry":
        choose = c["learn"]
        evaluate = c["value"]
        actual = c["actual"][j]
    else:
        choose = evaluate = bayes_values(c["logit_s"], q, c["rates"])
        actual = bayes_values(c["logit_t"][j : j + 1], q, c["rates"])[0]
    best_fixed = int((weights @ choose).argmax())
    adapt = choose.argmax(1)
    return (
        float(weights @ evaluate[:, best_fixed]),
        float(weights @ evaluate[np.arange(len(adapt)), adapt]),
        best_fixed,
        int(actual.argmax()),
    )


def run(data, out):
    torch.set_num_threads(1)
    DESIGN["prior_test"] = PLAN["test"]
    saved = torch.load(ROOT / "research/latent-prediction/latent.pt", weights_only=True)
    net = Predictor().eval()
    net.load_state_dict(saved["net"])
    fit, cal, sc, te = [
        dataset(data, k, (net, saved["mean"], saved["std"]))
        for k in ("fit", "residual_calibration", "unlabeled_forks", "prior_test")
    ]
    pred, _ = forecast_geometry(fit, cal, sc, te, "latent")
    rows = []
    cues = []
    endpoints = []
    for n in (60, 80):
        c = [make_components(fit, cal, sc, te, pred, b, n) for b in (0, 1)]
        for support in PLAN["supports_ms"]:
            values = []
            for part in c:
                match = part["scenario_soft"] == (support == 65)
                choices = part["learn"][match].argmax(axis=1)
                values.append(
                    part["value"][match][np.arange(len(choices)), choices].mean()
                )
            endpoints.append(
                dict(
                    ticks=n,
                    support=support,
                    walk=values[0],
                    pivot=values[1],
                    gain=values[1] - values[0],
                )
            )
        keys = te["k"][group(te, 0, 0, n)]
        truth = np.array(
            [
                [
                    metrics(te["physical"][group(te, b, a, n)], PLAN["goal"])[2]
                    for a in range(5)
                ]
                for b in (0, 1)
            ]
        )
        for j, (seed, s, *_) in enumerate(keys):
            with np.load(data / f"preview-{seed + 1000}.npz") as raw:
                pp = c[0]["classifier"].predict_proba(log_rms(raw["signals"]))[:, 1]
            if n == 60:
                cues.append(
                    dict(
                        seed=seed,
                        support=s,
                        preview_seed=seed + 1000,
                        p_soft=pp[int(s == 65)],
                    )
                )
            for channel, preview, q in [
                ("masked", 0, 0.5),
                ("matched", s, pp[int(s == 65)]),
                ("independent", 20, 0.5),
                ("independent", 65, 0.5),
            ]:
                q = float(np.clip(float(q), 1e-8, 1 - 1e-8))
                for method in ("geometry", "bayes"):
                    policies = [plan(v, q, method, j) for v in c]
                    for anticipate in (0, 1):
                        val = [p[anticipate] for p in policies]
                        b = int(val[1] > val[0])
                        for feedback in (0, 1):
                            a = [p[2 + feedback] for p in policies]
                            d, pv = [int(truth[t, a[t], j]) for t in (0, 1)]
                            rows.append(
                                dict(
                                    seed=seed,
                                    support=s,
                                    ticks=n,
                                    model=method,
                                    channel=channel,
                                    preview=preview,
                                    p_soft=q,
                                    anticipate=anticipate,
                                    feedback=feedback,
                                    p_direct=val[0],
                                    p_pivot=val[1],
                                    first=b,
                                    action_d=a[0],
                                    action_p=a[1],
                                    direct=d,
                                    pivot=pv,
                                    success=(d, pv)[b],
                                )
                            )
    pd.DataFrame(endpoints).to_csv(out / "endpoints.csv", index=False)
    df = pd.DataFrame(rows)
    df.to_csv(
        out / "decisions.csv.gz",
        index=False,
        compression={"method": "gzip", "mtime": 0},
    )
    pd.DataFrame(cues).to_csv(out / "preview.csv", index=False)
    return df


def summarize(df, out):
    keys = ["seed", "support", "ticks", "model", "channel", "anticipate", "feedback"]
    # Integrate out the previous support under random reassignment.
    m = (
        df.groupby(keys)[["p_direct", "p_pivot", "first", "direct", "pivot", "success"]]
        .mean()
        .reset_index()
    )
    m["delta"] = m["pivot"] - m.direct
    m["delta_hat"] = m.p_pivot - m.p_direct
    m.groupby(keys[2:]).agg(
        n=("seed", "size"),
        successes=("success", "sum"),
        pivots=("first", "sum"),
        direct_success=("direct", "sum"),
        pivot_success=("pivot", "sum"),
        gain=("delta", "mean"),
        forecast=("delta_hat", "mean"),
    ).to_csv(out / "summary.csv")
    effects = []
    for (model, n), r in m.groupby(["model", "ticks"]):

        def vals(channel, fore, feedback, col):
            z = r[
                (r.channel == channel)
                & (r.anticipate == fore)
                & (r.feedback == feedback)
            ]
            return z.set_index(["seed", "support"])[col].sort_index()

        def effect(ch):
            return vals(ch, 1, 1, "success") - vals(ch, 0, 1, "success")

        def changes(ch):
            return abs(vals(ch, 1, 1, "first") - vals(ch, 0, 1, "first"))

        tests = {
            "anticipation_interaction": effect("matched") - effect("masked"),
            "anticipation_matched": effect("matched"),
            "anticipation_masked": effect("masked"),
            "switch_due_to_anticipation_matched": changes("matched"),
            "switch_due_to_anticipation_masked": changes("masked"),
            "switch_due_to_preview": abs(
                vals("matched", 1, 1, "first") - vals("masked", 1, 1, "first")
            ),
            "preview_success": vals("matched", 1, 1, "success")
            - vals("masked", 1, 1, "success"),
        }
        for ch in ("masked", "matched"):
            for b in ("direct", "pivot"):
                tests[ch + "_" + b + "_feedback"] = vals(ch, 1, 1, b) - vals(
                    ch, 1, 0, b
                )
        for label, x in tests.items():
            paired = x.groupby("seed").mean().to_numpy()
            ci = np.quantile(
                np.random.default_rng(1563).choice(paired, (5000, len(paired))).mean(1),
                [0.025, 0.975],
            )
            effects.append(
                dict(
                    model=model,
                    ticks=n,
                    contrast=label,
                    estimate=paired.mean(),
                    ci_low=ci[0],
                    ci_high=ci[1],
                )
            )
    pd.DataFrame(effects).to_csv(out / "effects.csv", index=False)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--out", type=Path, default=OUT)
    a = p.parse_args()
    summarize(run(a.data, a.out), a.out)
