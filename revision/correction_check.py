"""Independently recover the paired choices from bit masks, then draw validation results."""

import argparse
import csv
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
MOVES = ("direct", "wait", "positive", "negative")
GEOMETRY = ("both_empty", "low_empty", "high_empty", "shared", "disjoint")
KEY = ("task", "grid", "window_ms")


def read(folder, name):
    with (folder / f"correction_{name}.csv").open() as f:
        return list(csv.DictReader(f))


def close(a, b):
    if abs(float(a) - float(b)) > 2e-12 or not np.isfinite(float(a) + float(b)):
        raise ValueError(f"{a} and {b} disagree")


def scores(row):
    # Enumerate successes for each candidate suffix by reading bits directly.
    n = int(row["plans"])
    task, grid = row["task"], row["grid"]
    assert (
        n
        == {("walk", "base"): 16, ("walk", "fine"): 81, ("push", "base"): 28, ("push", "fine"): 91}[
            task, grid
        ]
    )
    lo, hi = (int(row[g + "_mask"], 16) for g in ("low", "high"))
    full = (1 << n) - 1
    for g, v in [("low", lo), ("high", hi)]:
        assert 0 <= v <= full and v.bit_count() == int(row[g + "_count"])
        if task == "walk":
            fails = 0
            for k in ("position", "heading", "upright"):
                fails |= int(row[f"{g}_{k}_fail"], 16)
            assert full ^ fails == v
    assert (lo & hi).bit_count() == int(row["shared_count"])
    kind = (
        "both_empty"
        if not (lo or hi)
        else "low_empty"
        if not lo
        else "high_empty"
        if not hi
        else "shared"
        if lo & hi
        else "disjoint"
    )
    assert kind == row["geometry"]
    p, q = float(row["p1_low"]), float(row["p1_high"])
    assert 0 <= p <= 1 and 0 <= q <= 1
    paid = row["movement"] in MOVES[2:]
    if not paid:
        assert p == q == 0
    fee = 0.05 if paid else 0

    # Maximize separately for the two possible observations by enumeration.
    def optimum(w1, w2):
        return max(0.5 * (w1 * ((lo >> s) & 1) + w2 * ((hi >> s) & 1)) for s in range(n))

    blind = optimum(1, 1) - fee
    informed = optimum(1 - p, 1 - q) + optimum(p, q) - fee
    oracle = optimum(1, 0) + optimum(0, 1) - fee if paid else blind
    return blind, informed, oracle


def check(folder):
    masks = {}
    counts = {}
    for r in read(folder, "masks"):
        key = tuple(r[k] for k in KEY) + (r["split"], r["movement"])
        uid = key + (int(r["row"]),)
        assert uid not in masks
        masks[uid] = scores(r)
        counts.setdefault(key, Counter())[r["geometry"]] += 1
    assert len(masks) == 7168 and len(counts) == 48
    geometry = read(folder, "geometry")
    assert len(geometry) == len(counts)
    for r in geometry:
        c = counts[tuple(r[k] for k in KEY) + (r["split"], r["movement"])]
        assert all(int(r[k]) == c[k] for k in GEOMETRY) and sum(c.values()) == int(r["n"])
    groups = {}
    for r in read(folder, "rows"):
        key = tuple(r[k] for k in KEY)
        moves = MOVES if r["menu"] == "wait" else ("direct", "positive", "negative")
        vals = [masks[key + ("validation", m, int(r["row"]))] for m in moves]
        for col, net, v in zip(
            ("denied", "allowed", "perfect_action"),
            ("denied_net", "allowed_net", "perfect_net"),
            zip(*vals),
        ):
            top = max(v)
            selected = next(m for m, t in zip(moves, v) if top - t <= 1e-12)
            assert selected == r[col]
            close(top, r[net])
        for option, flag in [("allowed", "switch"), ("perfect_action", "perfect")]:
            close(r[flag], r["denied"] in MOVES[:2] and r[option] in MOVES[2:])
        close(r["access"], float(r["allowed_net"]) - float(r["denied_net"]))
        close(r["perfect_access"], float(r["perfect_net"]) - float(r["denied_net"]))
        close(r["local_access"], float(r["local_sensor"]) + float(r["local_motion"]))
        groups.setdefault(key + (r["menu"],), []).append(r)
    summary = read(folder, "summary")
    assert len(summary) == len(groups) == 12
    for r in summary:
        group = groups[tuple(r[k] for k in KEY) + (r["menu"],)]
        expected = 32 if r["task"] == "walk" else 256
        assert int(r["n"]) == len(group) == expected and [int(x["row"]) for x in group] == list(
            range(expected)
        )
        for key in r:
            if key in KEY + ("menu", "n") or key.endswith("_se"):
                continue
            v = np.array([float(x[key]) for x in group])
            if key + "_se" in r:
                close(r[key], v.mean())
                close(r[key + "_se"], v.std(ddof=1) / np.sqrt(len(v)))
            else:
                close(r[key], v.sum())
    print(
        "Checked 7,168 masks, 48 geometry summaries and",
        sum(map(len, groups.values())),
        "decisions on 12 paired comparisons.",
    )
    return counts


def draw(folder, counts):
    colors = ["#364b64", "#779ec4", "#d9e3ed", "#00847e", "#d25b19"]
    labels = [
        "Neither gain",
        "High gain only",
        "Low gain only",
        "One common plan",
        "Different plans required",
    ]
    plt.rcParams.update(
        {
            "font.size": 10,
            "text.color": "#172639",
            "axes.labelcolor": "#324356",
            "axes.edgecolor": "#a2afbb",
            "xtick.color": "#324356",
            "ytick.color": "#324356",
        }
    )
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 5.7))
    fig.subplots_adjust(left=0.185, right=0.976, bottom=0.235, top=0.75, wspace=0.11)
    fig.text(0.028, 0.924, "Which corrections remain possible?", fontsize=18, weight="bold")
    fig.text(
        0.028,
        0.862,
        "MicroDuck in MuJoCo   /   32 paired validation starts   /   hidden yaw gain 0.6 or 1.4   /   unchanged target and fee",
        color="#52667a",
    )
    y = np.array([9, 8, 7, 6, 4, 3, 2, 1])
    for idx, (ax, grid) in enumerate(zip(axes, ["base", "fine"])):
        data = np.array(
            [
                [counts["walk", grid, str(ms), "validation", m][k] for k in GEOMETRY]
                for ms in (1200, 1300)
                for m in MOVES
            ]
        )
        assert (data.sum(1) == 32).all()
        ax.set_title(
            ("A    16 ordered corrections", "B    81 ordered corrections")[idx],
            loc="left",
            weight="bold",
            pad=10,
        )
        left = np.zeros(8)
        for j, (c, name) in enumerate(zip(colors, labels)):
            values = data[:, j]
            ax.barh(y, values, color=c, label=name, left=left, height=0.77)
            for x, row, width in zip(left, y, values):
                if width:
                    ax.text(
                        x + width / 2,
                        row,
                        str(width),
                        ha="center",
                        va="center",
                        color="white" if j in (0, 3, 4) else "#112f50",
                        weight="bold",
                        size=8.5,
                    )
            left += values
        ax.set(
            yticks=y,
            yticklabels=["Direct", "Wait", "Yaw +", "Yaw −"] * 2 if not idx else [],
            ylim=(0.3, 9.7),
            xticks=[0, 8, 16, 24, 32],
            xlim=(0, 32),
        )
        ax.spines[["right", "left", "top"]].set_visible(False)
        ax.tick_params(axis="y", length=0, pad=8)
        ax.axhline(5, color="#ccd5dd", lw=0.8)
        if not idx:
            for yy, v in [(7.5, "1.2 s"), (2.5, "1.3 s")]:
                ax.text(
                    -0.31,
                    yy,
                    v,
                    transform=ax.get_yaxis_transform(),
                    ha="left",
                    va="center",
                    weight="bold",
                    fontsize=12,
                )
    fig.legend(
        *axes[0].get_legend_handles_labels(),
        loc="lower center",
        bbox_to_anchor=(0.5, 0.077),
        frameon=False,
        ncol=5,
        columnspacing=1.5,
    )
    fig.text(
        0.028,
        0.037,
        "Each row uses the same starts. Only the last category can benefit from distinguishing the gains after that movement.",
        color="#52667a",
        fontsize=10,
    )
    fig.savefig(folder / "correction.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path, nargs="?", default=ROOT)
    args = p.parse_args()
    draw(args.folder, check(args.folder))
