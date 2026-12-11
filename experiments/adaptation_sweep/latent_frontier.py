"""Evaluate a compact action-conditioned predictor on the frozen frontier."""
import argparse
import json
from pathlib import Path

import numpy as np
from sklearn.decomposition import PCA
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

from frontier import (
    FULL, NAMES, PRIORS, REDUCED, action_values, contexts, emissions, interval,
    observed, read,
)
from search import score


def predict_paths(paths):
    """Learn a shared trajectory basis and conditional latent means.

    Resample correlated latent residuals across support for the same
    gesture and continuation. Only fit trajectories enter the predictor.
    """
    steps, channels = paths.shape[-2:]
    scale = StandardScaler()
    standardized = scale.fit_transform(paths.reshape(-1, steps * channels))
    basis = PCA(n_components=12, svd_solver="full")
    codes = basis.fit_transform(standardized).reshape(*paths.shape[:4], -1)
    seeds, supports, gestures, commands, width = codes.shape
    cell_inputs = np.eye(supports * gestures * commands)
    model = Ridge(alpha=1)
    model.fit(np.tile(cell_inputs, (seeds, 1)), codes.reshape(-1, width))
    average = model.predict(cell_inputs).reshape(supports, gestures, commands, width)
    residual = codes - average
    residual -= residual.mean((0, 1), keepdims=True)
    draws = average[None] + residual.reshape(seeds * supports, 1, gestures, commands, width)
    estimates = scale.inverse_transform(basis.inverse_transform(draws.reshape(-1, width)))
    return estimates.reshape(*draws.shape[:-1], steps, channels)


def experiment(development, evaluation, selection, start, count):
    train, features = read(development, 15000, 24)
    simulated = predict_paths(train)
    fitted_features = [f[:12] for f in features]
    proposed = emissions(fitted_features, [f[12:24] for f in features])
    design = json.loads(selection.read_text())
    frozen = []
    for scenario in design["scenarios"]:
        goal, prior = scenario["goal"], PRIORS[scenario["prior_id"]]
        geometry = score(simulated, goal).mean(0)
        posterior = contexts(proposed, prior)
        forecast = np.einsum(
            "rscg,c->rg", action_values(posterior, geometry).max(-1), prior
        ) / posterior.shape[1]
        frozen.append((scenario, geometry, forecast))

    paths, features = read(evaluation, start, count)
    realized = emissions(fitted_features, features)
    comparisons = []
    reports = []
    for scenario, geometry, forecast in frozen:
        prior = PRIORS[scenario["prior_id"]]
        posterior = contexts(realized, prior)
        chosen = forecast.argmax(-1)
        reward = observed(score(paths, scenario["goal"]),
                          action_values(posterior, geometry).argmax(-1))
        weighted = np.einsum("rscg,c->rsg", reward, prior)
        gaps = weighted[:, :, 1] - weighted[:, :, 0]
        comparisons.append(np.stack([
            weighted[FULL, :, chosen[FULL]] - weighted[FULL, :, design["fixed_gesture"]],
            weighted[FULL, :, chosen[FULL]] - weighted[FULL, :, chosen[REDUCED]],
        ]))
        reports.append(dict(regime=scenario["regime"],
                            values=weighted.mean(1).tolist(),
                            forecast_gaps=(forecast[:, 1] - forecast[:, 0]).tolist(),
                            measured_gaps=gaps.mean(1).tolist(),
                            gap_intervals=interval(gaps).tolist(),
                            choices=[NAMES[i] for i in chosen]))
    aggregate = np.mean(comparisons, axis=0)
    return dict(rows=reports, gains=aggregate.mean(1).tolist(),
                intervals=interval(aggregate).tolist())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("development", type=Path)
    cli.add_argument("selection", type=Path)
    cli.add_argument("evaluation", type=Path)
    cli.add_argument("--start", type=int, required=True)
    cli.add_argument("--count", type=int, required=True)
    args = cli.parse_args()
    print(json.dumps(experiment(args.development, args.evaluation, args.selection,
                                args.start, args.count), indent=2))
