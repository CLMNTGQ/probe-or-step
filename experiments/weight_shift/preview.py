"""Generate prior observations using separate resets on the same simulated supports."""

import argparse
from pathlib import Path
import numpy as np
from collect import Bench, FIRST

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ["rl", "walk", "out"]:
        cli.add_argument("--" + key, type=Path, required=True)
    args = cli.parse_args()
    bench = Bench(args.rl.resolve(), args.walk)
    for seed in range(13000, 13064):
        start = bench.reset(seed)
        signals = []
        for support in [20, 65]:
            bench.restore(start)
            bench.m.geom_solref[bench.floor] = [support / 1000, 1]
            _, obs = bench.run(FIRST[0], 25)
            signals.append(obs[-20:])
        np.savez_compressed(
            args.out / f"preview-{seed}.npz", signals=signals, supports=[20, 65]
        )
