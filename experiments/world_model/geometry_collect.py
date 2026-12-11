"""Generate the prespecified geometry and value-of-feedback experiment grid."""

import argparse
from pathlib import Path
from collect import Bench, collect

SPLITS = [
    (range(2024, 2032), [20, 65]),
    (range(3000, 3008), [20, 65]),
    (range(2040, 2048), [20, 65]),
    (range(7000, 7032), [40]),
    (range(8000, 8032), [20, 65, 35, 55]),
]

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("rl", "walk", "data"):
        p.add_argument("--" + k, type=Path, required=True)
    p.add_argument("--shard", type=int, default=0)
    p.add_argument("--shards", type=int, default=1)
    a = p.parse_args()
    a.data.mkdir(exist_ok=True, parents=True)
    bench = Bench(a.rl.resolve(), a.walk)
    for seeds, supports in SPLITS:
        for i in list(seeds)[a.shard :: a.shards]:
            collect(bench, i, supports, a.data)
