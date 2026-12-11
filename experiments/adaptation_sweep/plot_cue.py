"""Show probing frequency and incremental value on the primary goal."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def plot(result, output):
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.6), layout="constrained")
    colors = {"Task": "#118374", "Empirical": "#b56630"}
    for i, (name, method) in enumerate(result[0]["models"].items()):
        rows = method["by_reliability"]
        x = np.arange(len(rows)) + (i - .5) * .10
        axes[0].plot(x, [100 * row["probe_rate"] for row in rows], marker="o",
                     color=colors[name], label=name)
        gains = [row["anticipation_gain"] for row in rows]
        means = 100 * np.array([item["mean"] for item in gains])
        low, high = (100 * np.array([item["ci95"] for item in gains])).T
        axes[1].errorbar(x, means, yerr=[means - low, high - means],
                         fmt="o", capsize=3, color=colors[name])
    axes[0].set(title="How often is rolling selected?", ylabel="Roll selected (%)",
                ylim=(-5, 105))
    axes[1].set(title="Does anticipating the trace pay?", ylabel="Success gain (pp)")
    axes[1].axhline(0, color="grey", linewidth=.7)
    for ax in axes:
        ax.set(xticks=range(3), xticklabels=["25%", "70%", "95%"],
               xlabel="Reliability of pre-action support cue", xlim=(-.2, 2.2))
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].legend(frameon=False)
    plt.rcParams["svg.fonttype"] = "none"
    fig.savefig(output)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("result", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    plot(json.loads(args.result.read_text()), args.output)
