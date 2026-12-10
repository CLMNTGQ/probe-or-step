"""Aggregate paired V2 decision scores and measure single-CPU planning latency."""

import argparse
import time
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from latent_prediction import Predictor, load_windows, write


def summary(out):
    df = pd.read_csv(out / "decisions.csv")
    base = pd.read_csv(out / "paired-decisions-5.csv").rename(
        columns={
            "method": "model",
            "support_ms": "support",
            "motion_ticks": "ticks",
            "p_direct": "score_direct",
            "p_probe": "score_probe",
            "chose_probe": "first",
        }
    )
    df = pd.concat([df, base.assign(condition="clean")], ignore_index=True)
    df["group"] = np.where(df.support == 40, "intermediate", "familiar")
    rows = []
    for (model, cond, group, n), sub in df.groupby(
        ["model", "condition", "group", "ticks"]
    ):
        success = sub.success.mean()
        cluster = sub.groupby("seed").success.mean().to_numpy()
        ci = np.quantile(
            np.random.default_rng(42).choice(cluster, (5000, len(cluster))).mean(1),
            [0.025, 0.975],
        )
        rows.append(
            dict(
                model=model,
                condition=cond,
                group=group,
                ticks=n,
                starts=len(cluster),
                comparisons=len(sub),
                successes=sub.success.sum(),
                probe_choices=sub["first"].sum(),
                success_ci_low=ci[0],
                success_ci_high=ci[1],
                forecast_gain=(sub.score_probe - sub.score_direct).mean(),
                measured_gain=(sub.probe - sub.direct).mean(),
                best_fixed_branch_minus_selector=max(
                    sub.probe.mean(), sub.direct.mean()
                )
                - success,
            )
        )
    write(out / "selector-summary.csv", rows)


@torch.no_grad()
def benchmark(out, data):
    torch.set_num_threads(1)
    k, x, u, y = load_windows(data, [6000])
    rows = []
    for kind in ["latent", "observation"]:
        saved = torch.load(out / f"{kind}.pt", weights_only=True)
        m = Predictor().eval()
        m.load_state_dict(saved["net"])
        with np.load(out / f"{kind}-reader.npz") as r:
            coeff = torch.as_tensor(r["coef"] / r["scale"], dtype=torch.float32)
            bias = torch.as_tensor(
                r["intercept"] - r["coef"] @ (r["mean"] / r["scale"]),
                dtype=torch.float32,
            )
        for n in (60, 80):
            idx = np.flatnonzero((k[:, 1] == 20) & (k[:, 4] == n))
            durations = []
            for repeat in range(120):
                t = time.perf_counter_ns()
                start = m.encode(
                    ((x[idx[0], 0] - saved["mean"]) / saved["std"])[None]
                ).expand(10, -1)
                for j in range(2 + n // 20):
                    start = m.advance(start, u[idx, j])
                _ = (start @ coeff.T + bias).reshape(2, 5).amax(1).argmax().item()
                if repeat >= 20:
                    durations.append((time.perf_counter_ns() - t) / 1e6)
            rows.append(
                dict(
                    method=kind,
                    ticks=n,
                    median_cpu_ms=np.median(durations),
                    p95_cpu_ms=np.quantile(durations, 0.95),
                )
            )
    write(out / "latency.csv", rows)
    falls = 0
    total = 0
    for seed in range(6000, 6032):
        with np.load(data / f"{seed}.npz") as r:
            falls += (np.nanmin(r["pose"][:, :, 3], axis=1) < 0.5).sum()
            total += len(r["keys"])
    print(f"{falls} sampled falls in {total} simulated branches")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--test", type=Path, required=True)
    a = p.parse_args()
    summary(a.output)
    benchmark(a.output, a.test)
