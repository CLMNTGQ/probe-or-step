"""One development shard, using original rollout snapshots and sensor features."""
import contextlib
import json
import sys
from pathlib import Path
from dense import sim

sim.FIRST = {str(v): (v,0,0) for v in (.2,.23,.26)}


class Approach(sim.Bench):
    def run(self, cmd, ticks):
        pose, signal = super().run(cmd, ticks)
        if ticks == 25 and cmd in sim.FIRST.values():
            self.endpoint = pose[-1,:2].tolist()
        return pose, signal


if __name__ == '__main__':
    rl, walk, start, stride = sys.argv[1:]
    with contextlib.redirect_stdout(sys.stderr):
        bench = Approach(Path(rl).resolve(), Path(walk).resolve())
    for i in range(int(start),64,int(stride)):
        for row in bench.sample(2026121300+i):
            row['endpoint'] = bench.endpoint
            print(json.dumps(row,separators=(',',':'),allow_nan=False),flush=True)
