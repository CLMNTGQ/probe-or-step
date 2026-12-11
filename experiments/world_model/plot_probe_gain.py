"""Plot the policy-specific, paired value of probing and the corresponding forecast."""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

out = Path(__file__).resolve().parents[2] / "research/geometry-probe"
df = pd.read_csv(out / "decisions.csv")
fig, axes = plt.subplots(1, 2, figsize=(8, 3.8), sharey=True, layout="constrained")
for ax, (goal, title) in zip(
    axes, [("primary", "Primary target"), ("transfer", "Transfer target")]
):
    block = df[(df.goal == goal) & (df.model == "latent")]
    for j, (n, adaptive) in enumerate([(60, 0), (60, 1), (80, 0), (80, 1)]):
        r = block[(block.ticks == n) & (block.adaptive == adaptive)]
        gain = (r.probe - r.direct).groupby(r.seed).mean().to_numpy() * 100
        low, high = np.quantile(
            np.random.default_rng(763).choice(gain, (5000, len(gain))).mean(1),
            [0.025, 0.975],
        )
        ax.errorbar(
            j - 0.07,
            gain.mean(),
            yerr=[[gain.mean() - low], [high - gain.mean()]],
            fmt="o",
            color="#166d67",
            capsize=3,
            label="Measured (95% interval)" if j == 0 else None,
        )
        ax.scatter(
            j + 0.07,
            100 * (r.p_probe - r.p_direct).mean(),
            marker="x",
            color="#a54b1e",
            label="Pre-action forecast" if j == 0 else None,
        )
    ax.axhline(0, color="#535353", lw=0.8)
    ax.set_xticks(
        range(4), ["2.2 s\nfixed", "2.2 s\nadaptive", "2.6 s\nfixed", "2.6 s\nadaptive"]
    )
    ax.set_title(title)
    ax.grid(axis="y", alpha=0.2)
axes[0].set_ylabel("Pivot minus direct success (pp)")
axes[1].legend(fontsize=8, loc="lower right")
fig.savefig(out / "probe-gain.pdf")
fig.savefig(out / "probe-gain.svg")
