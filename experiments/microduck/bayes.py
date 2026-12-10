"""Fit on development seeds, freeze the selector and score paired held-out episodes."""
import argparse
import csv
import gzip
import json
from itertools import product
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from scipy.special import softmax
from scipy.stats import multivariate_normal

mpl.rcParams.update({"svg.hashsalt": "microduck-branch-v1", "svg.fonttype": "none"})
ROOT = Path(__file__).resolve().parent
DESIGN = json.loads((ROOT / "design.json").read_text())
BRANCHES = ("direct", "probe")
SUPPORTS = ("firm", "soft")


def read_runs(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt") as f:
        rows = [json.loads(line) for line in f]
    keyed = {(r["seed"], r["support"], r["branch"], r["action"]): r for r in rows}
    seeds = [*range(*DESIGN["train_seeds"]), *range(*DESIGN["test_seeds"])]
    expected = set(product(seeds, SUPPORTS, BRANCHES, range(3)))
    if len(keyed) != len(rows) or set(keyed) != expected:
        raise ValueError("Incomplete, duplicated or unexpected branch grid")
    return keyed


def per_branch(grid, seeds, branch):
    rows = [[[grid[i, s, branch, a] for a in range(3)] for s in SUPPORTS] for i in seeds]
    features = np.array([[[r["feature"] for r in support] for support in seed] for seed in rows])
    if not np.all(features == features[:, :, :1, :]):
        raise ValueError("Continuation changed a pre-continuation measurement")
    dwell = np.array([[[r["dwell"] for r in support] for support in seed] for seed in rows])
    fallen = np.array([[[r["fallen"] for r in support] for support in seed] for seed in rows])
    if not np.isfinite(dwell).all() or not np.isfinite(features).all():
        raise ValueError("Invalid simulated observations")
    return np.log(np.maximum(features[:, :, 0], 1e-8)), dwell, fallen


def outcome(samples, goal, cm, degrees):
    _, poses, fallen = samples
    xy_error = np.linalg.norm(poses[..., :2] - np.array(goal[:2]), axis=-1)
    phi = poses[..., 2] - np.deg2rad(goal[2])
    angle_error = np.abs(np.arctan2(np.sin(phi), np.cos(phi)))
    return (~fallen & (xy_error.max(-1) <= cm / 100) &
            (angle_error.max(-1) <= np.deg2rad(degrees)))


class Belief:
    def __init__(self, x):
        self.likelihoods = []
        for i in range(len(SUPPORTS)):
            cov = np.cov(x[:, i].T)
            cov = 0.8 * cov + 0.2 * np.diag(np.diag(cov)) + 1e-5 * np.eye(len(cov))
            self.likelihoods.append(multivariate_normal(x[:, i].mean(0), cov))

    def posterior(self, features):
        prior = DESIGN["prior_firm"]
        logits = np.stack([d.logpdf(features) for d in self.likelihoods], axis=-1)
        return softmax(logits + np.log([prior, 1 - prior]), axis=-1)

    def prior_predictive(self):
        # Stratified integration of the fitted emission model before any test movement.
        rng = np.random.default_rng(731)
        return [self.posterior(d.rvs(4096, random_state=rng)) for d in self.likelihoods]


def evaluate(grid):
    train = range(*DESIGN["train_seeds"])
    test = range(*DESIGN["test_seeds"])
    rng = np.random.default_rng(281)
    boots = rng.integers(len(test), size=(5000, len(test)))
    predictions, diagnostics, records = {}, {}, []
    for branch in BRANCHES:
        dev = per_branch(grid, train, branch)
        held = per_branch(grid, test, branch)
        model = Belief(dev[0])
        posterior = model.posterior(held[0])
        future = model.prior_predictive()
        diagnostics[branch] = dict(
            id_accuracy=float((posterior.argmax(-1) == np.arange(2)).mean()),
            fallen_rollouts=int(held[2].sum()))
        for name, goal in DESIGN["goals"].items():
            for cm, deg in product(DESIGN["position_cm"], DESIGN["heading_deg"]):
                # Beta(1,1) posterior mean of success conditional on regime and primitive.
                rates = (1 + outcome(dev, goal, cm, deg).sum(0)) / (2 + len(train))
                forecast = np.average([np.max(draw @ rates, axis=-1).mean() for draw in future],
                                      weights=[DESIGN["prior_firm"], 1 - DESIGN["prior_firm"]])
                decisions = (posterior @ rates).argmax(-1)
                labels = outcome(held, goal, cm, deg)
                actual = np.take_along_axis(labels, decisions[..., None], axis=-1)[..., 0]
                blind = labels[..., rates.mean(axis=0).argmax()]
                predictions[name, cm, deg, branch] = forecast, actual, blind
    for name, cm, deg in product(DESIGN["goals"], DESIGN["position_cm"], DESIGN["heading_deg"]):
        d, direct, blind_d = predictions[name, cm, deg, "direct"]
        p, probe, blind_p = predictions[name, cm, deg, "probe"]
        diff = (probe.astype(float) - direct).mean(axis=1)
        lo, hi = np.quantile(diff[boots].mean(axis=1), [.025, .975])
        records.append(dict(goal=name, cm=cm, degrees=deg, predicted_direct=d, predicted_probe=p,
                            direct=direct.mean(), probe=probe.mean(), predicted_gain=p-d,
                            gain=diff.mean(), ci_low=lo, ci_high=hi, blind_direct=blind_d.mean(),
                            blind_probe=blind_p.mean(), selected="probe" if p > d else "direct"))
    return records, diagnostics


def plot(rows, path):
    fig, axes = plt.subplots(1, 2, figsize=(9, 4), layout="constrained", sharex=True, sharey=True)
    for ax, name in zip(axes, DESIGN["goals"]):
        block = [r for r in rows if r["goal"] == name]
        grid = np.array([r["gain"] for r in block]).reshape(4, 4).T * 100
        im = ax.imshow(grid, cmap="RdBu", vmin=-100, vmax=100, origin="lower", aspect="auto")
        for (i, j), val in np.ndenumerate(grid):
            ax.text(j, i, f"{val:+.1f}", va="center", ha="center",
                    color="white" if abs(val) > 60 else "black")
        ax.set_xticks(range(4), DESIGN["position_cm"])
        ax.set_yticks(range(4), DESIGN["heading_deg"])
        ax.set_title(f"Target heading {DESIGN['goals'][name][2]}°")
        ax.set_xlabel("Position tolerance (cm)")
    axes[0].set_ylabel("Heading tolerance (degrees)")
    fig.colorbar(im, ax=axes, label="Probe − direct (percentage points)")
    fig.suptitle("MicroDuck MuJoCo · held-out paired success difference")
    fig.savefig(path, metadata={"Date": None} if path.suffix == ".svg" else {"CreationDate": None, "ModDate": None})
    plt.close(fig)


def calibration_plot(rows, path):
    fig, ax = plt.subplots(figsize=(6, 5), layout="constrained")
    ax.plot([-100, 8], [-100, 8], "--", color=".5", label="Exact agreement")
    for marker, (name, goal) in zip(("o", "s"), DESIGN["goals"].items()):
        group = [r for r in rows if r["goal"] == name]
        x = 100 * np.array([r["predicted_gain"] for r in group])
        y = 100 * np.array([r["gain"] for r in group])
        lower = y - 100 * np.array([r["ci_low"] for r in group])
        upper = 100 * np.array([r["ci_high"] for r in group]) - y
        ax.errorbar(x, y, yerr=[lower, upper], fmt=marker, markersize=4, alpha=.7,
                    label=f"{goal[2]}° target", capsize=2)
    ax.set(xlabel="Pre-action Bayesian forecast (percentage points)",
           ylabel="Held-out paired gain (percentage points)",
           title="Does the estimated gain agree with simulated outcomes?")
    ax.set_aspect("equal", adjustable="box")
    ax.legend(frameon=False)
    fig.savefig(path, metadata={"Date": None})
    plt.close(fig)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("data", type=Path)
    cli.add_argument("outdir", type=Path)
    args = cli.parse_args()
    args.outdir.mkdir(parents=True, exist_ok=True)
    records, diagnostics = evaluate(read_runs(args.data))
    with (args.outdir / "scores.csv").open("w") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    (args.outdir / "diagnostics.json").write_text(json.dumps(diagnostics, indent=2) + "\n")
    plot(records, args.outdir / "paired-gains.svg")
    plot(records, args.outdir / "paired-gains.pdf")
    calibration_plot(records, args.outdir / "forecast-check.svg")
    print(diagnostics)
    print(next(r for r in records if [r["goal"], r["cm"], r["degrees"]] == DESIGN["primary"]))
