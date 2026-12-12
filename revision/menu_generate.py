"""Amendment 5 development validation only. Run shards in ascending order."""
import contextlib
import json
import sys
from pathlib import Path
from dense import sim

sim.FIRST = {'0.2': (.2,0,0)}
if __name__ == '__main__':
    rl,walk,start,stride = sys.argv[1:]
    with contextlib.redirect_stdout(sys.stderr):
        bench = sim.Bench(Path(rl).resolve(),Path(walk).resolve())
    for i in range(int(start),128,int(stride)):
        for row in bench.sample(2026121700+i):
            print(json.dumps(row,separators=(',',':'),allow_nan=False),flush=True)
