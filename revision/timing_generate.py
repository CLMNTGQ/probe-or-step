"""Generate one shard of the two-decision MicroDuck bank."""
import contextlib
import json
from pathlib import Path
import sys
import numpy as np
from dense import sim

COMMANDS = [sim.FOLLOW[i] for i in [0,1,4,5,6,9]]


def generate(bench, seed):
    initial = bench.reset(seed)
    origin = initial[0].xpos[bench.root,:2].copy()
    rot = initial[0].xmat[bench.root].reshape(3,3)
    yaw = np.arctan2(rot[1,0],rot[0,0])
    basis = np.array([[np.cos(yaw),-np.sin(yaw)],[np.sin(yaw),np.cos(yaw)]])
    for support,tau in sim.SUPPORTS.items():
        bench.m.geom_solref[bench.floor] = [tau,1]
        bench.restore(initial)
        approach,signals = bench.run((.2,0,0),25)
        packet = np.sqrt(np.mean(signals**2,axis=0)).tolist()
        root = bench.snapshot()
        for a,u in enumerate(COMMANDS):
            bench.restore(root)
            first,_ = bench.run(u,40)
            waypoint = ((first[-1,:2]-origin)@basis)[0]
            mid = bench.snapshot()
            for b,v in enumerate(COMMANDS):
                bench.restore(mid)
                second,_ = bench.run(v,40)
                hold,_ = bench.run((0,0,0),25)
                tail = hold[-10:,:3].copy()
                tail[:,:2] = (tail[:,:2]-origin)@basis
                tail[:,2] = np.arctan2(np.sin(tail[:,2]-yaw),np.cos(tail[:,2]-yaw))
                fallen = any((s[:,3]<.5).any() for s in (approach,first,second,hold))
                yield dict(seed=seed,support=support,a=a,b=b,packet=packet,waypoint=waypoint,
                           fallen=fallen,dwell=tail.round(8).tolist())


if __name__=='__main__':
    rl,walk,start,stride = sys.argv[1:]
    with contextlib.redirect_stdout(sys.stderr):
        bench = sim.Bench(Path(rl).resolve(),Path(walk).resolve())
    for i in range(int(start),64,int(stride)):
        for row in generate(bench,2026121800+i):
            print(json.dumps(row,separators=(',',':'),allow_nan=False),flush=True)
