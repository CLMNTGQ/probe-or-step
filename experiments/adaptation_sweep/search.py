"""Select a goal on development starts and evaluate it on fresh starts."""
import argparse
import itertools
import json
from pathlib import Path

import numpy as np


def load(directory, start, count):
    records = []
    for seed in range(start, start + count):
        with np.load(directory / f"{seed}.npz") as record:
            records.append(record["trajectories"])
    paths = np.stack(records)
    if not np.isfinite(paths).all():
        raise ValueError("Non-finite trajectories")
    return paths


def score(paths, goal):
    heading, radius, tolerance, deadline = goal
    dwell = paths[..., deadline - 10:deadline, :]
    error = dwell[..., 2] - np.deg2rad(heading)
    return (
        (np.linalg.norm(dwell[..., :2] - [0.15, 0.04], axis=-1) <= radius)
        & (np.abs(np.arctan2(np.sin(error), np.cos(error))) <= np.deg2rad(tolerance))
    ).all(-1) & (paths[..., :deadline, 3].min(-1) >= 0.5)


def fit(success):
    return success.mean((0, 1)).argmax(-1), success.mean(0).argmax(-1)


def outcomes(success, common, oracle):
    fixed = np.take_along_axis(success, common[None, None, :, None], -1)[..., 0]
    informed = np.take_along_axis(success, oracle[None, ..., None], -1)[..., 0]
    return fixed, informed


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("development", type=Path)
    cli.add_argument("selection", type=Path)
    cli.add_argument("--fresh", type=Path)
    args = cli.parse_args()
    development = load(args.development, 15000, 40)
    if args.fresh is None:
        candidates = []
        grid = itertools.product(range(0, 61, 5), (.025, .04, .055),
                                 (5, 10, 15), (95, 100, 105, 110))
        for goal in grid:
            success = score(development, goal)
            common, oracle = fit(success[:24])
            fixed, informed = outcomes(success[24:], common, oracle)
            f, a = fixed.sum((0, 1)), informed.sum((0, 1))
            for probe in (1, 2):
                margins = [a[probe] - f[probe], a[probe] - a[0], a[probe] - f.max()]
                if min(margins) > 0:
                    candidates.append((int(min(margins)), int(sum(margins)), goal, probe))
        if not candidates:
            print("No qualifying development goal.")
            return
        _, _, goal, probe = max(candidates)
        common, oracle = fit(score(development[:24], goal))
        chosen = dict(goal=goal, probe=probe, common=common.tolist(), oracle=oracle.tolist(),
                      qualifying=len(candidates))
        args.selection.write_text(json.dumps(chosen, indent=2) + "\n")
        print(chosen)
        paths = development[24:]
    else:
        chosen = json.loads(args.selection.read_text())
        paths = load(args.fresh, 16000, 16)
    fixed, informed = outcomes(score(paths, chosen["goal"]),
                               np.array(chosen["common"]), np.array(chosen["oracle"]))
    print("fixed:", fixed.sum((0, 1)), "informed:", informed.sum((0, 1)))
    probe = chosen["probe"]
    for label, baseline in (("same gesture, common continuation", fixed[..., probe]),
                            ("adaptive walk", informed[..., 0])):
        delta = informed[..., probe].astype(int) - baseline
        rng = np.random.default_rng(16000)
        boot = delta[rng.integers(len(delta), size=(5000, len(delta)))].mean((1, 2))
        print(label, "wins", (delta > 0).sum(), "losses", (delta < 0).sum(),
              "gain", delta.mean(), "95% seed interval", np.quantile(boot, [.025, .975]))


if __name__ == "__main__":
    main()
