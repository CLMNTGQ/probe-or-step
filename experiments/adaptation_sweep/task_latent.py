"""Compare a task-aligned conditional outcome model with the shared-menu references."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.special import ndtri
from scipy.stats import qmc

from frontier import FULL, REDUCED, PRIORS
from latent_frontier import predict_paths
from search import score
from stop_menu import load
from timing import NAMES, estimate, fit_likelihood, forecast, outcomes, sliced

GOALS = [(0, .04, 15, 110), (0, .035, 12, 110), (0, .045, 18, 110)]


def encode(paths):
    dwell = paths[..., -10:, :]
    position = np.linalg.norm(dwell[..., :2] - [.15, .04], axis=-1).max(-1)
    angle = dwell[..., 2]
    heading = np.abs(np.arctan2(np.sin(angle), np.cos(angle))).max(-1)
    tilt = 1 - paths[..., 3].min(-1)
    return np.stack((position, heading, tilt), axis=-1)


def successful(latent, goal):
    return (latent <= [goal[1], np.deg2rad(goal[2]), .5]).all(-1)


def conditional_draws(encoded):
    log_values = np.log(np.maximum(encoded, 1e-8))
    average = log_values.mean(0)
    deviations = log_values - average
    covariance = np.einsum("s...i,s...j->...ij", deviations, deviations) / (len(encoded) - 1)
    covariance *= .9 + .1 * np.eye(3)
    factor = np.linalg.cholesky(covariance + np.eye(3) * 1e-8)
    uniforms = qmc.Sobol(3, scramble=True, seed=521).random_base2(12)
    return np.exp(average + np.einsum("...ij,nj->n...i", factor, ndtri(uniforms)))


def evaluate(development, evaluation):
    fit, features = load(development, 20000, 24)
    test, test_features = load(evaluation, 22000, 64)
    encoding = encode(fit)
    draws = conditional_draws(encoding)
    pca_samples = predict_paths(fit)
    training = sliced(features, slice(12))
    imagined = fit_likelihood(training, sliced(features, slice(12, 24)))
    measured = fit_likelihood(training, test_features)
    prior = PRIORS[0]
    reports, differences = [], []
    for goal in GOALS:
        reference = score(fit, goal)
        np.testing.assert_array_equal(reference, successful(encoding, goal))
        truth = score(test, goal)
        np.testing.assert_array_equal(truth, successful(encode(test), goal))
        methods = {
            "Bayesian": reference.mean(0),
            "PCA": score(pca_samples, goal).mean(0),
            "Task": successful(draws, goal).mean(0),
        }
        row, selected = {}, {}
        for name, geometry in methods.items():
            prediction = forecast(imagined, geometry, prior)
            branch = outcomes(measured, geometry, truth, prior)
            reduced, full = prediction.argmax(-1)
            selected[name] = branch[FULL, :, full]
            row[name] = dict(choice=[NAMES[reduced], NAMES[full]],
                             successes=round(selected[name].sum() * 4),
                             brier=float(np.square(geometry - truth).mean()),
                             branch_values=branch.mean(1).tolist(),
                             forecast=prediction.tolist(),
                             anticipation=estimate(selected[name] - branch[FULL, :, reduced]))
        delta = np.stack([selected["Task"] - selected[name] for name in ("PCA", "Bayesian")])
        differences.append(delta)
        reports.append(dict(goal=goal, models=row, task_minus_pca=estimate(delta[0]),
                            task_minus_bayesian=estimate(delta[1])))
    mean_difference = np.mean(differences, axis=0)
    return dict(goals=reports, mean_task_minus_pca=estimate(mean_difference[0]),
                mean_task_minus_bayesian=estimate(mean_difference[1]))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("development", type=Path)
    cli.add_argument("evaluation", type=Path)
    args = cli.parse_args()
    print(json.dumps(evaluate(args.development, args.evaluation), indent=2))
