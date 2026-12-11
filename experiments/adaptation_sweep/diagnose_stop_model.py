"""Post-hoc diagnostic of latent prediction errors at the frozen goals."""
import argparse
import json
from pathlib import Path

import numpy as np
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

from frontier import FULL, PRIORS
from latent_frontier import predict_paths
from search import score
from stop_menu import EVALUATION_COUNT, EVALUATION_START, FIT_START, load
from timing import NAMES, forecast, outcomes, fit_likelihood, sliced, estimate


def reconstruct(paths):
    scale = StandardScaler()
    normalized = scale.fit_transform(paths.reshape(-1, np.prod(paths.shape[-2:])))
    basis = PCA(n_components=12, svd_solver="full").fit(normalized)
    return scale.inverse_transform(basis.inverse_transform(basis.transform(normalized))).reshape(paths.shape)


def diagnose(development, evaluation, design):
    fit_paths, features = load(development, FIT_START, 24)
    evaluation_paths, evaluation_features = load(evaluation, EVALUATION_START, EVALUATION_COUNT)
    train = sliced(features, slice(12))
    imagined = fit_likelihood(train, sliced(features, slice(12, 24)))
    measured = fit_likelihood(train, evaluation_features)
    variants = [("Empirical", fit_paths), ("Reconstructed", reconstruct(fit_paths)),
                ("Latent", predict_paths(fit_paths))]
    reports = []
    for scenario in design["scenarios"]:
        goal, prior = scenario["goal"], PRIORS[scenario["prior_id"]]
        empirical = score(fit_paths, goal)
        evaluated = score(evaluation_paths, goal)
        result = {}
        outcomes_by_method = {}
        for name, training_paths in variants:
            scored = score(training_paths, goal)
            geometry = scored.mean(0)
            predicted = forecast(imagined, geometry, prior)
            action = predicted[FULL].argmax()
            realized = outcomes(measured, geometry, evaluated, prior)[FULL]
            outcomes_by_method[name] = realized[:, action]
            result[name] = dict(
                choice=NAMES[action], expected=predicted[FULL].tolist(),
                observed=realized.mean(0).tolist(),
                mean_abs_cell_payoff_change=float(np.abs(geometry - empirical.mean(0)).mean()),
            )
            if name == "Reconstructed":
                result[name]["fit_outcome_change"] = float((scored != empirical).mean())
        for name, observed in outcomes_by_method.items():
            result[name]["gain_over_empirical_choice"] = estimate(
                observed - outcomes_by_method["Empirical"])
        reports.append(dict(regime=scenario["regime"], variants=result))
    return reports


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("development", "selection", "evaluation"):
        cli.add_argument(name, type=Path)
    opts = cli.parse_args()
    design = json.loads(opts.selection.read_text())
    print(json.dumps(diagnose(opts.development, opts.evaluation, design), indent=2))
