"""Plot matched roll-minus-walk effects at the frozen boundary goal."""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def plot(data, output):
    row = data["rows"][0]
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.35), layout="constrained", sharex=True)
    for ax, (method, values) in zip(axes, row["methods"].items()):
        for info, (label, color) in enumerate((("Pose", "#476f89"), ("Pose + trace", "#c26731"))):
            y = np.arange(2) + (info * 2 - 1) * 0.11
            rows = values["roll_vs_matched_walk"][info]
            centers = 100 * np.array([item["mean"] for item in rows])
            low, high = (100 * np.array([item["ci95"] for item in rows])).T
            ax.errorbar(centers, y, xerr=[centers - low, high - centers], fmt="o",
                        markersize=5, linewidth=1.5, capsize=3, color=color,
                        label=label)
        ax.axvline(0, color="#34434c", linewidth=0.8)
        ax.set(title=method, yticks=[0, 1], yticklabels=["0.30 s", "0.50 s"],
               xlabel="Roll minus matched walk (percentage points)", ylim=(-.4, 1.45))
        ax.invert_yaxis()
        ax.grid(axis="x", linewidth=0.5, alpha=0.5)
        ax.spines[["top", "right", "left"]].set_visible(False)
    handles, labels = axes[0].get_legend_handles_labels()
    axes[1].legend(handles, labels, loc="lower right", frameon=False)
    fig.suptitle("First-movement duration at a shared 2.20 s deadline", fontsize=14)
    plt.rcParams["svg.fonttype"] = "none"
    fig.savefig(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    plot(json.loads(args.results.read_text()), args.output)
