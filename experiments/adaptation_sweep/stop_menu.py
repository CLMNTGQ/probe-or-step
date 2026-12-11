"""Replay a shared choice of continuation stop times for every first gesture."""
import argparse
import json
from pathlib import Path

import numpy as np

from frontier import PRIORS, read
from search import score
from timing import DURATIONS, discovery, estimate, evaluate

STOP_TICKS = (50, 60)
FIT_START = 20000
EVALUATION_START = 21000
EVALUATION_COUNT = 64


def load(directory, start, count):
    paths, features = [], []
    for first in DURATIONS:
        records = [read(directory / str(first) / str(stop), start, count)
                   for stop in STOP_TICKS]
        baseline_features = records[0][1]
        for _, alternative_features in records[1:]:
            for baseline, alternative in zip(baseline_features, alternative_features):
                np.testing.assert_array_equal(baseline, alternative)
        paths.append(np.concatenate([trajectory for trajectory, _ in records], axis=3))
        features.append(baseline_features)
    return np.concatenate(paths, axis=2), features


def expanded_reachability(paths, design):
    """Isolate menu expansion while preserving the same resets and commands."""
    reports = []
    for scenario in design["scenarios"]:
        prior = PRIORS[scenario["prior_id"]]
        success = score(paths, scenario["goal"])
        fixed_stop = success[..., success.shape[-1] // 2 :].any(axis=-1)
        both_stops = success.any(axis=-1)
        gain = np.einsum("scg,c->sg", both_stops.astype(int) - fixed_stop, prior)
        rate = np.einsum("scg,c->g", fixed_stop, prior) / len(paths)
        reports.append(dict(regime=scenario["regime"], fixed_1_20_s=rate.tolist(),
                            expansion_gain=[estimate(values) for values in gain.T]))
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("development", type=Path)
    parser.add_argument("selection", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    discover = commands.add_parser("discover")
    discover.add_argument("frontier", type=Path)
    confirm = commands.add_parser("evaluate")
    confirm.add_argument("evaluation", type=Path)
    diagnostic = commands.add_parser("reachability")
    diagnostic.add_argument("evaluation", type=Path)
    args = parser.parse_args()
    options = dict(loader=load, fit_start=FIT_START)
    if args.command == "discover":
        discovery(args.development, args.selection, args.frontier, **options)
    elif args.command == "reachability":
        paths, _ = load(args.evaluation, EVALUATION_START, EVALUATION_COUNT)
        design = json.loads(args.selection.read_text())
        print(json.dumps(expanded_reachability(paths, design), indent=2))
    else:
        report = evaluate(args.development, args.evaluation, args.selection,
                          EVALUATION_START, EVALUATION_COUNT, **options)
        report["continuation_ticks"] = STOP_TICKS
        print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
