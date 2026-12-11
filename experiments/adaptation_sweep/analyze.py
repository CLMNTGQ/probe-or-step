"""Compare common and support-conditioned continuations on separate seeds."""
import argparse
from pathlib import Path

import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    args = parser.parse_args()
    trajectories = []
    for seed in range(15000, 15040):
        with np.load(args.data / f"{seed}.npz") as record:
            trajectories.append(record["trajectories"])
    paths = np.stack(trajectories)
    if not np.isfinite(paths).all():
        raise ValueError("Non-finite trajectories")
    print("Max trajectory difference at each contact time when varying friction:",
          np.abs(paths[:, ::2] - paths[:, 1::2]).max(axis=(0, 2, 3, 4, 5)))
    dwell = paths[..., -10:, :]
    yaw_error = dwell[..., 2] - np.deg2rad(25)
    wrapped_error = np.arctan2(np.sin(yaw_error), np.cos(yaw_error))
    success = (
        (np.linalg.norm(dwell[..., :2] - [0.15, 0.04], axis=-1) <= 0.04)
        & (np.abs(wrapped_error) <= np.deg2rad(10))
    ).all(-1) & (paths[..., 3].min(-1) >= 0.5)
    for gesture, name in enumerate(("Walk", "Roll +10", "Roll -10")):
        fit = success[:24, :, gesture]
        evaluation = success[24:, :, gesture]
        common = fit.mean(axis=(0, 1)).argmax()
        conditioned = fit.mean(axis=0).argmax(axis=-1)
        fixed = evaluation[:, :, common]
        oracle = evaluation[:, np.arange(fit.shape[1]), conditioned]
        print(name, common, conditioned.tolist(), fixed.sum(), oracle.sum(),
              (oracle & ~fixed).sum(), (fixed & ~oracle).sum())


if __name__ == "__main__":
    main()
