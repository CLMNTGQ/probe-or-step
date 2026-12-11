"""Replay a shared choice of continuation stop times for every first gesture."""
import argparse
import json
from pathlib import Path

import numpy as np

from frontier import read
from timing import DURATIONS, discovery, evaluate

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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("development", type=Path)
    parser.add_argument("selection", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    discover = commands.add_parser("discover")
    discover.add_argument("frontier", type=Path)
    confirm = commands.add_parser("evaluate")
    confirm.add_argument("evaluation", type=Path)
    args = parser.parse_args()
    options = dict(loader=load, fit_start=FIT_START)
    if args.command == "discover":
        discovery(args.development, args.selection, args.frontier, **options)
    else:
        report = evaluate(args.development, args.evaluation, args.selection,
                          EVALUATION_START, EVALUATION_COUNT, **options)
        report["continuation_ticks"] = STOP_TICKS
        print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
