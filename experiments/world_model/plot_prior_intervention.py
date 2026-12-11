"""Render the prespecified preview intervention and the post hoc prior-response diagnostic."""

import argparse
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[2] / "research/prior-intervention"
COLORS = ["#20716f", "#ac582d"]


def plot(data):
    cue = pd.read_csv(OUT / "preview.csv")
    ends = pd.read_csv(OUT / "endpoints.csv")
    fig, ax = plt.subplots(1, 3, figsize=(10, 3.0), layout="constrained")
    with np.load(data / "preview-10000.npz") as trace:
        for i, s in enumerate(trace["supports"]):
            ax[0].plot(
                np.arange(20) * 0.02 + 0.12,
                trace["signals"][i, :, 2],
                color=COLORS[i],
                label=f"{s} ms",
            )
    ax[0].set(
        xlabel="Previous walk (s)",
        ylabel="Gyro z (rad/s)",
        title="A   One preview pair",
    )
    ax[0].legend(frameon=False, fontsize=8)
    for i, s in enumerate([20, 65]):
        vals = cue.loc[cue.support == s, "p_soft"].to_numpy()
        ax[1].plot(
            np.sort(vals),
            np.arange(1, len(vals) + 1) / len(vals),
            color=COLORS[i],
            lw=3,
        )
    ax[1].axvline(0.5, ls=":", color="#555555")
    ax[1].set(
        xlim=(-0.05, 1.05),
        xlabel="Inferred probability of soft support",
        ylabel="Cumulative fraction",
        title="B   64 previews per support",
    )
    for i, n in enumerate([60, 80]):
        v = ends[ends.ticks == n].sort_values("support").gain.to_numpy() * 100
        ax[2].plot(
            [0, 1], v, color=COLORS[i], marker="o", label=f"{1 + n / 50:.1f} s schedule"
        )
        ax[2].scatter([0.5], [v.mean()], color=COLORS[i], s=22)
    ax[2].axhline(0, color="#555555", lw=1)
    ax[2].set(
        xlabel="Prior probability of soft support",
        ylabel="Predicted pivot gain (pp)",
        title="C   First-action decision",
    )
    ax[2].legend(frameon=False, fontsize=8)
    for panel in ax:
        panel.tick_params(labelsize=8)
        panel.spines[["top", "right"]].set_visible(False)
    for ext in ["pdf", "svg"]:
        fig.savefig(OUT / f"prior-response.{ext}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", required=True, type=Path)
    plot(p.parse_args().data)
