"""Generate manuscript panels from the paired results."""
import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np


def draw(directory, output):
    def read(name):
        return json.loads((directory / (name + "-results.json")).read_text())

    control = read("delayed")["cases"]
    benchmark = read("push")["persistent"]
    grid = read("grid")
    plt.rcParams.update({"font.size": 9, "svg.fonttype": "none"})
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.55), layout="constrained")
    blue, orange, green = "#305b80", "#c6602d", "#078473"
    t = np.arange(4, 17, 4)
    for r, color in zip([1., .8, .5], [blue, green, orange]):
        row = next(item for item in control if item["retention"] == r and
                   item["reliability"] == .5 and item["delay_s"] == 12)
        axes[0].plot(t, row["probe_minus_skip"]["mean"], "o-", color=color,
                     label=f"Retention {r:.0%}", markersize=4)
    axes[0].set(title="A   First release at 12 s", ylabel="Test minus skip (utility)",
                xlabel="Elapsed time (s)", xticks=t, ylim=(-.16, .34))
    axes[0].legend(frameon=False, loc="upper left", fontsize=8)
    for key, label, color in (("history_vs_latest", "All history vs. latest", blue),
                              ("forced_trace", "First transient", orange)):
        record = benchmark[key]
        axes[1].plot(t, record["mean"], "o-", label=label, color=color, markersize=4)
        axes[1].fill_between(t, *np.array(record["ci95"]).T, color=color, alpha=.16)
    axes[1].set(title="B   Sequential pushing", xlabel="Elapsed time (s)", xticks=t,
                ylabel="Paired utility gain", ylim=(-.075,.65))
    axes[1].legend(frameon=False, loc="upper left", fontsize=8)
    for ax in axes[:2]:
        ax.axhline(0, color="gray", lw=.65)
    for i, (method, label, color) in enumerate([("prototypes","4 prototypes",blue),
                                               ("bilinear","25 bilinear",green),
                                               ("physical","25 physics",orange)]):
        values = [grid[family][method]["utility"][-1] for family in ("dry", "mixed")]
        axes[2].bar(np.arange(2)+(i-1)*.23, values, width=.21, color=color, label=label)
    axes[2].set(title="C   Transfer at 16 s", ylabel="Mission utility",
                xticks=[0,1], xticklabels=["Dry", "Dry + viscous"], ylim=(0,4.7))
    axes[2].legend(frameon=False, loc="upper right", fontsize=8)
    for ax in axes:
        ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(output)


if __name__ == "__main__":
    import sys
    draw(Path(sys.argv[1]), sys.argv[2])
