"""Replay all added rolls, removing only the measurement at the selected block."""
import json
from pathlib import Path
import sys
import numpy as np
from continuous import Bench, Continuous, run, SEEDS


def events(src):
    for fit in SEEDS:
        for i in range(33000,33024):
            rows = json.loads((src/f'{fit}-{i}-full.json').read_text())
            for t,row in enumerate(rows):
                if row['gesture']%2==1 and np.argmax(row['scores']['blind'])%2==0:
                    yield fit,i,t,rows


if __name__ == '__main__':
    _, weights, rl, walk, src, shard, count = sys.argv
    src = Path(src)
    bench = Bench(Path(rl).resolve(),Path(walk))
    friction = bench.m.geom_friction[bench.floor].copy()
    models = {s:Continuous(Path(weights),s) for s in SEEDS}
    for fit,i,t,rows in list(events(src))[int(shard)::int(count)]:
        rb = run(bench,models[fit],i,'full',friction,erase=t)
        assert rb[:t]==rows[:t]
        assert all(rb[t][k]==rows[t][k] for k in ('prior','scores','gesture','nearest'))
        assert rb[t]['belief']==rows[t]['prior']
        path = src/f'{fit}-{i}-erase-{t}.json'
        path.write_text(json.dumps(rb[t:t+6],allow_nan=False))
