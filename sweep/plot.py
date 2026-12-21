"""Build the manuscript figure from the frozen result tables."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from common import ROOT
from joint import read


def data(name):
    return read(ROOT / "results" / f"{name}.csv")


ink = "#153447"
teal = "#006F68"
amber = "#A04B1D"
quiet = "#466275"
plt.rcParams.update(
    {
        "font.size": 9,
        "text.color": ink,
        "axes.labelcolor": ink,
        "axes.titlecolor": ink,
        "xtick.color": quiet,
        "ytick.color": quiet,
        "axes.edgecolor": "#c3d4d7",
        "axes.titleweight": "bold",
        "pdf.fonttype": 42,
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)
folder = ROOT.parent / "paper" / "figures"
folder.mkdir(exist_ok=True, parents=True)

raw = data("contexts")
x = np.array([float(r["predicted_gross"]) - 0.05 for r in raw]) * 100
y = np.array([float(r["observed_gross"]) - 0.05 for r in raw]) * 100
fig, (ax, bx) = plt.subplots(1, 2, figsize=(8.35, 3.47), gridspec_kw={"width_ratios": [1, 1.08]})
fig.subplots_adjust(left=0.091, right=0.99, top=0.84, bottom=0.18, wspace=0.31)
ax.set_title("A    Predicted and observed gain", loc="left", pad=11, fontsize=10)
ax.plot([-110, 100], [-110, 100], color=quiet, ls="--", lw=1, zorder=1)
ax.axvline(0, color="#c3d4d7", lw=0.8)
ax.axhline(0, color="#c3d4d7", lw=0.8)
ax.scatter(x, y, color=teal, alpha=0.39, s=13, zorder=2, linewidths=0)
bins = [r for r in data("reliability") if r["fee"] == "0.05" and int(r["n"])]
ax.scatter(
    [100 * float(r["predicted"]) for r in bins],
    [100 * float(r["observed"]) for r in bins],
    color=amber,
    edgecolor="white",
    lw=0.6,
    s=37,
    zorder=3,
    marker="D",
)
ax.set(
    xlim=(-111, 101),
    ylim=(-111, 101),
    xticks=[-100, -50, 0, 50, 100],
    yticks=[-100, -50, 0, 50, 100],
    xlabel="Predicted Δ (points)",
    ylabel="Observed Δ (points)",
)
ax.text(-101, 81, "720 contexts", color=teal, weight="bold", fontsize=8.7)
ax.text(-101, 64, "4 occupied bins", color=amber, weight="bold", fontsize=8.7)
bx.set_title("B    Which comparison favors the arc?", loc="left", pad=11, fontsize=10)
t = [r for r in data("joint_counts") if r["fee"] == "0.05"]
u = np.arange(4)
bx.set_axisbelow(True)
bx.grid(axis="y", color="#dbe5e7", lw=0.6)
bx.axhline(0, color=ink, lw=0.85)
for offset, col, lab, c in [
    (-0.17, "delta_mean", "vs forward", teal),
    (0.17, "vs_fixed_mean", "vs best fitted fixed", amber),
]:
    v = np.array([float(r[col]) * 100 for r in t])
    bars = bx.bar(u + offset, v, 0.295, color=c, label=lab)
    bx.bar_label(bars, fmt="%+.1f", padding=2, fontsize=7.8, color=c)
bx.set(
    xticks=u,
    xticklabels=[r["radius_mm"] for r in t],
    ylim=(-66, 34),
    yticks=[-60, -40, -20, 0, 20],
    xlabel="Terminal radius (mm)",
    ylabel="Net difference (points)",
)
bx.legend(
    loc="lower left",
    bbox_to_anchor=(0, 0.885),
    frameon=False,
    fontsize=8.0,
    ncol=2,
    handlelength=1,
    handletextpad=0.45,
    columnspacing=1.3,
)
fig.savefig(
    folder / "calibration.pdf",
    bbox_inches="tight",
    pad_inches=0.045,
    metadata={"CreationDate": None},
)
