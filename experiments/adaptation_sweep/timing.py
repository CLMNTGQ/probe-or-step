"""Test two first-action durations at a common absolute deadline."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from frontier import (
    FULL, PRIORS, REDUCED, action_values, contexts, emissions, interval, observed,
    read, scenarios,
)
from latent_frontier import predict_paths
from search import score

DURATIONS = (15, 25)
NAMES = ("Walk 0.30 s", "Roll 0.30 s", "Walk 0.50 s", "Roll 0.50 s")
WALK = np.array([0, 2])
ROLL = np.array([1, 3])
ANCHOR = ((0, .04, 15, 110), 0)
MARGIN = .03


def load(directory, start, count):
    records = [read(directory / str(ticks), start, count) for ticks in DURATIONS]
    paths = np.concatenate([path for path, _ in records], axis=2)
    return paths, [features for _, features in records]


def fit_likelihood(features, inputs):
    return np.concatenate([emissions(fit, incoming)
                           for fit, incoming in zip(features, inputs)], axis=-2)


def sliced(features, selection):
    return [[view[selection] for view in duration] for duration in features]


def forecast(likelihood, geometry, prior):
    posterior = contexts(likelihood, prior)
    values = action_values(posterior, geometry).max(-1)
    return np.einsum("rscg,c->rg", values, prior) / values.shape[1]


def outcomes(likelihood, geometry, success, prior):
    posterior = contexts(likelihood, prior)
    rewards = observed(success, action_values(posterior, geometry).argmax(-1))
    return np.einsum("rscg,c->rsg", rewards, prior)


def discovery(directory, selection, table, *, loader=load, fit_start=18000):
    paths, features = loader(directory, fit_start, 48)
    training = sliced(features, slice(12))
    imagined = fit_likelihood(training, sliced(features, slice(12, 24)))
    measured = fit_likelihood(training, sliced(features, slice(24, None)))
    rows, candidates = [], []
    anchor = None
    for goal, prior_id, prior in scenarios():
        success = score(paths, goal)
        geometry = success[:24].mean(0)
        predicted = forecast(imagined, geometry, prior)
        development = outcomes(measured, geometry, success[24:], prior).mean(1)
        strongest_walk = int(WALK[development[FULL, WALK].argmax()])
        full_choice = int(predicted[FULL].argmax())
        reduced_choice = int(predicted[REDUCED].argmax())
        row = dict(goal=list(goal), prior_id=prior_id, forecast=predicted.tolist(),
                   development=development.tolist(), best_walk=strongest_walk,
                   choices=[reduced_choice, full_choice])
        if (goal, prior_id) == ANCHOR:
            anchor = dict(regime="previous boundary", **row)
        if reduced_choice in WALK and full_choice in ROLL:
            separation = min(
                predicted[FULL, full_choice] - predicted[FULL, WALK].max(),
                predicted[REDUCED, WALK].max() - predicted[REDUCED, ROLL].max(),
                development[FULL, full_choice] - development[FULL, strongest_walk],
                development[REDUCED, WALK].max() - development[REDUCED, ROLL].max(),
            )
            if separation >= MARGIN:
                candidates.append((separation, row))
        rows.append(row)
    if anchor is None:
        raise ValueError("Required boundary target is absent")
    goals = [anchor]
    distinct = [(margin, row) for margin, row in candidates
                if (tuple(row["goal"]), row["prior_id"]) != ANCHOR]
    if distinct:
        _, candidate = max(distinct, key=lambda item: item[0])
        goals.append(dict(regime="new candidate", **candidate))
    manifest = dict(goal_count=len(rows), qualifying_count=len(candidates), scenarios=goals)
    selection.write_text(json.dumps(manifest, indent=2) + "\n")
    with table.open("w") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps(manifest, indent=2))


def estimate(values):
    return dict(mean=values.mean().item(), ci95=interval(values[None])[0].tolist())


def evaluate(development, evaluation, selection, start, count, *, loader=load, fit_start=18000):
    paths, features = loader(development, fit_start, 24)
    fresh, fresh_features = loader(evaluation, start, count)
    training = sliced(features, slice(12))
    imagined = fit_likelihood(training, sliced(features, slice(12, 24)))
    measured = fit_likelihood(training, fresh_features)
    latent_paths = predict_paths(paths)
    rows = []
    for item in json.loads(selection.read_text())["scenarios"]:
        goal, prior = item["goal"], PRIORS[item["prior_id"]]
        success = score(fresh, goal)
        geometry = score(paths, goal).mean(0)
        oracle = np.take_along_axis(success, geometry.argmax(-1)[None, ..., None], -1)[..., 0]
        oracle_rates = np.einsum("scg,c->g", oracle, prior) / count
        hindsight = np.einsum("scg,c->g", success.any(-1), prior) / count
        methods, realizations = {}, {}
        for name, payoff in (("Bayesian", geometry), ("Latent", score(latent_paths, goal).mean(0))):
            guess = forecast(imagined, payoff, prior)
            results = outcomes(measured, payoff, success, prior)
            reduced, full = guess.argmax(-1)
            walk = item["best_walk"]
            reduced_roll = int(guess[REDUCED, ROLL].argmax())
            chosen_roll = int(ROLL[guess[FULL, ROLL].argmax()])
            reduced_walk = int(WALK[guess[REDUCED, WALK].argmax()])
            # The same full continuation is used after each first-action
            # decision in the anticipation contrast.
            adjudication_roll = (full if full in ROLL else chosen_roll)
            realizations[name] = results[FULL, :, full]
            info_effect = (results[FULL] - results[REDUCED]).T
            methods[name] = dict(
                forecast=guess.tolist(), observed=results.mean(1).tolist(),
                choice=[NAMES[reduced], NAMES[full]],
                forecast_error_by_branch=(guess - results.mean(1)).tolist(),
                roll_vs_matched_walk=[
                    [estimate(results[view, :, roll] - results[view, :, roll - 1])
                     for roll in ROLL] for view in (REDUCED, FULL)],
                trace_effect_by_action=[estimate(values) for values in info_effect],
                pose_only_best_roll_vs_walk=estimate(
                    results[REDUCED, :, ROLL[reduced_roll]] - results[REDUCED, :, reduced_walk]),
                full_best_roll_vs_fixed_walk=estimate(
                    results[FULL, :, adjudication_roll] - results[FULL, :, walk]),
                full_selected_vs_pose_selected_with_full_continuation=estimate(
                    results[FULL, :, full] - results[FULL, :, reduced]),
                full_selected_vs_fixed_walk=estimate(
                    results[FULL, :, full] - results[FULL, :, walk]),
            )
        rows.append(dict(regime=item["regime"], goal=goal, prior=prior,
                         oracle_rates=oracle_rates.tolist(),
                         hindsight_ceiling=hindsight.tolist(), methods=methods,
                         fixed_walk=NAMES[item["best_walk"]],
                         latent_vs_bayesian=estimate(
                             realizations["Latent"] - realizations["Bayesian"])))
    return dict(actions=NAMES, seed_start=start, seed_count=count, rows=rows)


def continuation_control(development, control, selection):
    """Post-hoc menu reachability with the same short first movement."""
    anchor = json.loads(selection.read_text())["scenarios"][0]
    results = {}
    for active_ticks, directory in ((70, development / "15"), (60, control)):
        paths, _ = read(directory, 18024, 24)
        results[active_ticks] = score(paths, anchor["goal"]).any(-1).mean(1)
    return {
        "hindsight_ceiling": {ticks: rates.mean(0).tolist() for ticks, rates in results.items()},
        "change_60_minus_70_ticks": [
            estimate(delta) for delta in (results[60] - results[70]).T
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("development", type=Path)
    parser.add_argument("selection", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    discover = commands.add_parser("discover")
    discover.add_argument("table", type=Path)
    confirm = commands.add_parser("evaluate")
    confirm.add_argument("evaluation", type=Path)
    confirm.add_argument("--start", type=int, default=19000)
    confirm.add_argument("--count", type=int, default=64)
    control = commands.add_parser("control")
    control.add_argument("diagnostic", type=Path)
    args = parser.parse_args()
    if args.command == "discover":
        discovery(args.development, args.selection, args.table)
    elif args.command == "control":
        print(json.dumps(continuation_control(args.development, args.diagnostic, args.selection),
                         indent=2))
    else:
        print(json.dumps(evaluate(args.development, args.evaluation, args.selection,
                                  args.start, args.count), indent=2))
