"""Audit announced trace availability on the reused secondary-goal data."""
import argparse
import json
from pathlib import Path

import numpy as np
from task_latent import GOALS, conditional_draws, encode, successful
from stop_menu import load
from search import score
from timing import NAMES, WALK, ROLL, fit_likelihood, forecast, outcomes, sliced, estimate


def audit(fit_dir, batches):
    goal = GOALS[2]
    prior = np.full(4, .25)
    fit, features = load(fit_dir, 20000, 24)
    training = sliced(features, slice(12))
    imagined = fit_likelihood(training, sliced(features, slice(12, 24)))
    geometries = {"Bayesian": score(fit, goal).mean(0),
                  "Task": successful(conditional_draws(encode(fit)), goal).mean(0)}
    reports = {}
    for model, geometry in geometries.items():
        prediction = forecast(imagined, geometry, prior)
        reduced, full = prediction.argmax(axis=1)
        returns = []
        for directory, start, count in batches:
            paths, observations = load(directory, start, count)
            measured = fit_likelihood(training, observations)
            returns.append(outcomes(measured, geometry, score(paths, goal), prior))
        joined = np.concatenate(returns, axis=1)
        reports[model] = dict(predicted=prediction.tolist(), choices=[NAMES[reduced], NAMES[full]],
                              observed=joined.mean(1).tolist(),
                              announcement_gain=estimate(joined[1,:,full]-joined[1,:,reduced]),
                              full_vs_each_walk=[estimate(joined[1,:,full]-joined[1,:,w]) for w in WALK],
                              observed_by_batch=[r.mean(1).tolist() for r in returns])
    return reports


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("fit", "development", "first", "second"):
        cli.add_argument(name, type=Path)
    args = cli.parse_args()
    development = audit(args.fit, [(args.development, 20024, 24)])
    reused = audit(args.fit, [(args.first, 22000, 64), (args.second, 23000, 64)])
    for name, result in reused.items():
        walk = int(np.argmax(np.array(development[name]["observed"])[1, WALK]))
        result["development_selected_walk"] = NAMES[WALK[walk]]
        result["gain_vs_development_walk"] = result["full_vs_each_walk"][walk]
    print(json.dumps(dict(development=development, reused=reused), indent=2))
