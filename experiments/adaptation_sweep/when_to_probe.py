"""Estimate first-action value under an intervention on pre-action information."""
import argparse
import json
from pathlib import Path

import numpy as np

from frontier import FULL, REDUCED
from search import score
from stop_menu import load
from task_latent import GOALS, conditional_draws, encode, successful
from timing import NAMES, ROLL, WALK, estimate, fit_likelihood, forecast, outcomes, sliced


def evaluate_reliability(reliability, imagined, measured, geometry, success):
    priors = np.full((4, 4), (1 - reliability) / 3)
    np.fill_diagonal(priors, reliability)
    forecasts = np.stack([forecast(imagined, geometry, prior) for prior in priors])
    # Symmetric cue channel and uniform context imply uniform marginal cue.
    fixed = forecasts[:, FULL].mean(0).argmax()
    unconditional = forecast(imagined, geometry, np.full(4, .25))[FULL].argmax()
    rows, values = [], []
    for cue, (prior, prediction) in enumerate(zip(priors, forecasts)):
        realized = outcomes(measured, geometry, success, prior)
        reduced, full = prediction.argmax(axis=1)
        full_returns = realized[FULL]
        predicted_gaps, measured_gaps = [], []
        for view in (REDUCED, FULL):
            roll = ROLL[prediction[view, ROLL].argmax()]
            walk = WALK[prediction[view, WALK].argmax()]
            predicted_gaps.append(float(prediction[view, roll] - prediction[view, walk]))
            measured_gaps.append(estimate(realized[view, :, roll] - realized[view, :, walk]))
        walk = WALK[prediction[FULL, WALK].argmax()]
        selected = full_returns[:, full]
        values.append(np.stack([selected, selected - full_returns[:, reduced],
                                selected - full_returns[:, walk], selected - full_returns[:, fixed],
                                selected - full_returns[:, unconditional],
                                selected - full_returns[:, WALK[0]], selected - full_returns[:, WALK[1]]]))
        strict = (predicted_gaps[0] < -.03 and predicted_gaps[1] > .03
                  and measured_gaps[0]["mean"] < -.03 and measured_gaps[1]["mean"] > .03)
        rows.append(dict(cue=cue, pose_choice=NAMES[reduced], full_choice=NAMES[full],
                         probes=bool(full in ROLL), predicted_gaps=predicted_gaps,
                         observed_gaps=measured_gaps, strict_reversal=bool(strict)))
    joint = np.mean(values, axis=0)
    names = ("success", "anticipation_gain", "gain_over_adaptive_walk", "gain_over_fixed",
             "gain_from_cue_in_first_choice", "gain_over_short_walk", "gain_over_long_walk")
    report = {name: estimate(per_seed) for name, per_seed in zip(names, joint)}
    report.update(reliability=reliability, fixed_choice=NAMES[fixed], cues=rows,
                  probe_rate=float(np.mean([row["probes"] for row in rows])))
    return report, joint


def experiment(dev, evaluation):
    fit, features = load(dev, 20000, 24)
    paths, test_features = load(evaluation, 23000, 64)
    draws = conditional_draws(encode(fit))
    train = sliced(features, slice(12))
    imagined = fit_likelihood(train, sliced(features, slice(12, 24)))
    measured = fit_likelihood(train, test_features)
    reports = []
    for goal in GOALS:
        success = score(paths, goal)
        methods = {}
        for name, geometry in (("Empirical", score(fit, goal).mean(0)),
                               ("Task", successful(draws, goal).mean(0))):
            records, weighted = [], []
            for reliability in (.25, .70, .95):
                record, values = evaluate_reliability(reliability, imagined, measured,
                                                      geometry, success)
                records.append(record)
                weighted.append(values)
            methods[name] = dict(by_reliability=records,
                                 ambiguous_minus_reliable_anticipation=estimate(
                                     weighted[0][1] - weighted[-1][1]))
        reports.append(dict(goal=goal, models=methods))
    return reports


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("development", type=Path)
    cli.add_argument("evaluation", type=Path)
    args = cli.parse_args()
    print(json.dumps(experiment(args.development, args.evaluation), indent=2))
