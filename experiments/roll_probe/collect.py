"""Paired sign-reversed body commands and a common walking baseline."""
import argparse
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments.weight_shift.collect import Bench, collect

GESTURES = [((0.2, 0, 0), 0), ((0, 0, 0), np.deg2rad(10)),
            ((0, 0, 0), np.deg2rad(-10))]

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ["rl", "walk", "out"]:
        cli.add_argument("--" + key, type=Path, required=True)
    for key in ["start", "count", "shards", "shard"]:
        cli.add_argument("--" + key, type=int, required=True)
    args = cli.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    bench = Bench(args.rl.resolve(), args.walk)
    for seed in range(args.start + args.shard, args.start + args.count, args.shards):
        collect(bench, seed, args.out, GESTURES)
