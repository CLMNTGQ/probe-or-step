"""Generate independent preview traces and fresh exhaustive task counterfactuals."""

import argparse
from pathlib import Path
import numpy as np
from collect import Bench, collect, FIRST


def record_preview(bench, seed, directory):
    start = bench.reset(seed)
    signals = []
    for support in [20, 65]:
        bench.restore(start)
        bench.m.geom_solref[bench.floor] = [support / 1000, 1]
        _, obs = bench.run(FIRST["direct"], 25)
        signals.append(obs[-20:])
    np.savez_compressed(
        directory / f"preview-{seed}.npz", signals=signals, supports=[20, 65]
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ["rl", "walk", "data"]:
        p.add_argument("--" + key, type=Path, required=True)
    p.add_argument("--shard", type=int, default=0)
    p.add_argument("--shards", type=int, default=1)
    a = p.parse_args()
    a.data.mkdir(exist_ok=True, parents=True)
    bench = Bench(a.rl.resolve(), a.walk)
    for seed in list(range(9000, 9064))[a.shard :: a.shards]:
        collect(bench, seed, [20, 65], a.data)
        bench.record_tick = None
        record_preview(bench, seed + 1000, a.data)
