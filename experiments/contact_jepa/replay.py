"""Exploratory counterfactual checks on every extra roll in the main JEPA runs."""
import sys
import json
from pathlib import Path
import numpy as np
from controller import ContactWorld
from route import Bench, mission
from network import SEEDS


def events(root):
    for fit in SEEDS:
        for i in range(24):
            seed = 32000+i
            run = json.loads((root/f'{seed}-jepa{fit}-full.json').read_text())
            for t,row in enumerate(run):
                if row['gesture']%2 and np.argmax(row['blind'])%2==0:
                    yield fit,seed,t,run


if __name__ == '__main__':
    _, weights, rl, walk, src, shard, count = sys.argv[:7]
    src = Path(src)
    bench = Bench(Path(rl).resolve(), Path(walk))
    friction = bench.m.geom_friction[bench.floor].copy()
    models = {s:ContactWorld(Path(weights)/f'jepa{s}.pt') for s in SEEDS}
    for fit,seed,t,base in list(events(src))[int(shard)::int(count)]:
        for kind in ('walk','erase'):
            path = src/f'fork-{fit}-{seed}-{t}-{kind}.json'
            if '--resume' in sys.argv and path.exists() and path.stat().st_size:
                if len(json.loads(path.read_text()))==min(6,16-t):
                    continue
            run = mission(bench,models[fit],seed,'full',friction,(t,kind),schedule_seed=seed-1000)
            assert run[:t]==base[:t] and run[t]['prior']==base[t]['prior']
            if kind=='erase':
                assert run[t]['gesture']==base[t]['gesture'] and run[t]['signal']==base[t]['signal']
                assert run[t]['belief']==run[t]['prior']
            else:
                assert run[t]['gesture']==np.argmax(base[t]['blind'])
            path.write_text(json.dumps(run[t:t+6],allow_nan=False))
