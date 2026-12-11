"""Generate the fresh paired evaluation grid for latent prediction."""

import argparse
from pathlib import Path
from collect import Bench, collect


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ["rl", "walk", "output"]:
        cli.add_argument("--" + key, type=Path, required=True)
    cli.add_argument("--shard", type=int, default=0)
    cli.add_argument("--shards", type=int, default=1)
    cli.add_argument("--start", type=int, default=6000)
    args = cli.parse_args()
    args.output.mkdir(exist_ok=True, parents=True)
    bench = Bench(args.rl.resolve(), args.walk)
    for seed in list(range(args.start, args.start + 32))[args.shard :: args.shards]:
        collect(bench, seed, [20, 65, 40], args.output)
