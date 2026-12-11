"""Separate first-action anticipation from downstream adaptation, keeping the other stage fixed."""

import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from geometry_probe import DESIGN, metrics


def paired_interval(x):
    means = x.groupby(level="seed").mean().to_numpy()
    lo, hi = np.quantile(
        np.random.default_rng(763).choice(means, (5000, len(means))).mean(1),
        [0.025, 0.975],
    )
    return means.mean(), lo, hi


def main(args):
    df = pd.read_csv(args.out / "decisions.csv")
    selections = []
    summary = []
    for (name, n, method), rows in df.groupby(["goal", "ticks", "model"]):
        fixed = rows[rows.adaptive == 0].set_index(["seed", "support"]).sort_index()
        rich = rows[rows.adaptive == 1].set_index(["seed", "support"]).sort_index()
        local = []
        for seed in range(*DESIGN["test"]):
            with np.load(args.data / f"{seed}.npz") as raw:
                truth = {}
                for (s, b, a, t), p in zip(raw["keys"], raw["pose"]):
                    if t != n:
                        continue
                    p = p[: 50 + n]
                    truth[s, b, a] = int(
                        metrics(
                            np.r_[p[-10:, :3].flatten(), p[:, 3].min()],
                            DESIGN["goals"][name],
                        )[2]
                    )
            for s in DESIGN["known"] + DESIGN["interpolated"]:
                row = rich.loc[seed, s]
                blind = fixed.loc[seed, s]
                measured = []
                for b, col in enumerate(("action_direct", "action_probe")):
                    assert truth[s, b, int(row[col])] == int(
                        row[["direct", "probe"][b]]
                    )
                    # Randomly reassign actions from the four support-specific traces
                    # of this very reset, preserving their marginal action frequencies.
                    shuffled = np.mean(
                        [
                            truth[s, b, int(rich.loc[(seed, t), col])]
                            for t in DESIGN["known"] + DESIGN["interpolated"]
                        ]
                    )
                    measured.append(truth[s, b, int(row[col])] - shuffled)
                cross = row[["direct", "probe"][int(blind["first"])]]
                local.append(
                    dict(
                        seed=seed,
                        support=s,
                        anticipation=row.success - cross,
                        adaptation=cross - blind.success,
                        rich_probe_gain=row.probe - row.direct,
                        blind_probe_gain=blind.probe - blind.direct,
                        match_walk=measured[0],
                        match_pivot=measured[1],
                    )
                )
        local = pd.DataFrame(local).set_index(["seed", "support"])
        local["relative_feedback"] = local.rich_probe_gain - local.blind_probe_gain
        for col in local.columns:
            estimate, lo, hi = paired_interval(local[col])
            summary.append(
                dict(
                    goal=name,
                    ticks=n,
                    model=method,
                    metric=col,
                    estimate=estimate,
                    ci_low=lo,
                    ci_high=hi,
                )
            )
    pd.DataFrame(summary).to_csv(args.out / "attribution.csv", index=False)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--data", type=Path, required=True)
    main(p.parse_args())
