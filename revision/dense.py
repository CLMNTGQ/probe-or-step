"""Generate development-only MicroDuck branches with the archived Bench."""
from pathlib import Path
import json
import sys
import contextlib
from itertools import product

sys.path.insert(0, str(Path.cwd() / 'experiments'))
from microduck import rollouts as sim

sim.FOLLOW = [(v, 0, w) for v,w in product((.21,.23,.25,.27),(.55,.65,.75,.85))]
if __name__ == '__main__':
    rl, walk, start, stride = sys.argv[1:]
    with contextlib.redirect_stdout(sys.stderr):
        bench = sim.Bench(Path(rl).resolve(), Path(walk).resolve())
    for i in range(int(start),64,int(stride)):
        for row in bench.sample(2026121200+i):
            print(json.dumps(row,separators=(',',':'),allow_nan=False),flush=True)
