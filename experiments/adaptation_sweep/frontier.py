"""Estimate the value of the first movement under matched information."""
import argparse
import csv
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.special import softmax
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from search import score

CONTEXTS = np.array([[20, .6], [20, 1], [65, .6], [65, 1]])
PRIORS = [(0.25,) * 4, *[tuple(row) for row in .1 + .6 * np.eye(4)]]
NAMES = ["Walk", "Roll +10"]
REDUCED, FULL = range(2)


def read(directory, start, count):
    fields = ("trajectories", "pose", "obs")
    records = []
    for seed in range(start, start + count):
        with np.load(directory / f"{seed}.npz") as archive:
            np.testing.assert_allclose(archive["conditions"], CONTEXTS)
            records.append([archive[name][:, :2] for name in fields])
    paths, pose, trace = (np.stack(values) for values in zip(*records))
    features = pose[:, :, :, -1]
    trace = np.log(np.maximum(1e-8, np.sqrt((trace[..., -20:, :] ** 2).mean(-2))))
    return paths, [features, np.concatenate([features, trace], axis=-1)]


def emissions(train, incoming):
    results = []
    for fit, obs in zip(train, incoming):
        by_gesture = []
        for gesture in range(2):
            model = make_pipeline(
                StandardScaler(),
                LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto"),
            )
            model.fit(fit[:, :, gesture].reshape(-1, fit.shape[-1]),
                      np.tile(np.arange(4), len(fit)))
            log_likelihood = model.decision_function(
                obs[:, :, gesture].reshape(-1, obs.shape[-1]))
            # With balanced fit classes, logit offsets differ from log likelihoods
            # only by an observation-dependent constant.
            by_gesture.append(log_likelihood.reshape(len(obs), 4, 4))
        results.append(np.stack(by_gesture, axis=2))
    return np.stack(results)


def contexts(log_likelihood, prior):
    return softmax(log_likelihood + np.log(prior), axis=-1)


def action_values(posterior, geometry_payoff):
    return np.einsum("rscgk,kgj->rscgj", posterior, geometry_payoff)


def observed(success, action):
    return np.take_along_axis(success[None], action[..., None], axis=-1)[..., 0]


def scenarios():
    for goal in itertools.product(range(0, 61, 5), (.025, .04, .055),
                                  (5, 10, 15), (95, 100, 105, 110)):
        for i, prior in enumerate(PRIORS):
            yield goal, i, np.array(prior)


def fit_search(directory, selection, frontier):
    paths, features = read(directory, 15000, 40)
    # Disjoint emission fit and dictionary of imagined first-movement responses.
    fit = [value[:12] for value in features]
    imagined = emissions(fit, [value[12:24] for value in features])
    dev = emissions(fit, [value[24:] for value in features])
    predicted_posterior = [contexts(imagined, prior) for prior in PRIORS]
    dev_posterior = [contexts(dev, prior) for prior in PRIORS]
    rows = []
    for goal, prior_id, prior in scenarios():
        success = score(paths, goal)
        geometry = success[:24].mean(0)
        forecast = np.einsum("rscg,c->rg", action_values(
            predicted_posterior[prior_id], geometry).max(-1), prior) / 12
        result = observed(success[24:], action_values(
            dev_posterior[prior_id], geometry).argmax(-1))
        actual = np.einsum("rscg,c->rg", result, prior) / 16
        forecast_gaps = forecast[:, 1] - forecast[:, 0]
        actual_gaps = actual[:, 1] - actual[:, 0]
        rows.append(dict(goal=list(goal), prior_id=prior_id,
                         predicted=forecast.tolist(), development=actual.tolist(),
                         predicted_reduced=float(forecast_gaps[REDUCED]),
                         predicted_full=float(forecast_gaps[FULL]),
                         observed_reduced=float(actual_gaps[REDUCED]),
                         observed_full=float(actual_gaps[FULL])))
    chosen = []
    # Use a common prior across selected goal regimes where possible so the
    # result does not rely on changing which support is tested.
    def margin(row, regime):
        values = [row["predicted_reduced"], row["observed_reduced"],
                  row["predicted_full"], row["observed_full"]]
        signs = {"walking": [-1, -1, -1, -1],
                 "movement": [1, 1, 1, 1],
                 "trace reversal": [-1, -1, 1, 1]}
        return min(a * b for a, b in zip(values, signs[regime]))

    for regime in ("walking", "movement", "trace reversal"):
        eligible = [r for r in rows if margin(r, regime) >= .02]
        if eligible:
            best = max(eligible, key=lambda r: (r["prior_id"] == 0, margin(r, regime)))
            chosen.append(dict(regime=regime, **best))
        print(regime, "qualifying scenarios", len(eligible))
    if not chosen:
        raise RuntimeError("No regime qualifies")
    dev_average = np.array([r["development"][FULL] for r in chosen]).mean(0)
    selection.write_text(json.dumps(
        dict(scenarios=chosen, fixed_gesture=int(dev_average.argmax())), indent=2) + "\n")
    with frontier.open("w") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(selection.read_text())


def evaluate(directory, evaluation, selection, start, count):
    train, features = read(directory, 15000, 24)
    paths, observations = read(evaluation, start, count)
    observed_likelihood = emissions([f[:12] for f in features], observations)
    design = json.loads(selection.read_text())
    per_seed = []
    rows = []
    for scenario in design["scenarios"]:
        goal = scenario["goal"]
        prior = PRIORS[scenario["prior_id"]]
        geometry = score(train, goal).mean(0)
        success = score(paths, goal)
        posterior = contexts(observed_likelihood, prior)
        reward = observed(success, action_values(posterior, geometry).argmax(-1))
        weighted = np.einsum("rscg,c->rsg", reward, prior)
        prediction = np.array(scenario["predicted"])
        gesture = prediction.argmax(-1)
        comparisons = np.stack([
            weighted[FULL, :, gesture[FULL]] - weighted[FULL, :, design["fixed_gesture"]],
            weighted[FULL, :, gesture[FULL]] - weighted[FULL, :, gesture[REDUCED]],
        ])
        per_seed.append(comparisons)
        gap = weighted[:, :, 1] - weighted[:, :, 0]
        rows.append(dict(regime=scenario["regime"], values=weighted.mean(1).tolist(),
                         gaps=gap.mean(1).tolist(), gap_intervals=interval(gap).tolist(),
                         choices=[NAMES[i] for i in gesture],
                         forecast_gaps=(prediction[:, 1] - prediction[:, 0]).tolist()))
    aggregate = np.mean(per_seed, axis=0)
    return dict(rows=rows, fixed=NAMES[design["fixed_gesture"]],
                gains=aggregate.mean(1).tolist(), intervals=interval(aggregate).tolist())


def interval(paired):
    rng = np.random.default_rng(320021)
    n = paired.shape[-1]
    indices = rng.integers(n, size=(5000, n))
    return np.quantile(paired[:, indices].mean(-1), [.025, .975], axis=-1).T


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("development", type=Path)
    parser.add_argument("selection", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    discover = commands.add_parser("discover")
    discover.add_argument("frontier", type=Path)
    confirm = commands.add_parser("evaluate")
    confirm.add_argument("evaluation", type=Path)
    confirm.add_argument("--start", type=int, required=True)
    confirm.add_argument("--count", type=int, required=True)
    args = parser.parse_args()
    if args.command == "discover":
        fit_search(args.development, args.selection, args.frontier)
    else:
        print(json.dumps(evaluate(args.development, args.evaluation, args.selection,
                                  args.start, args.count), indent=2))


if __name__ == "__main__":
    main()
