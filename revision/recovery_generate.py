"""Generate one shard of the three-command development forks, keeping common prefixes."""
import contextlib
import sys
from pathlib import Path
import numpy as np
from dense import sim

COMMANDS = [sim.FOLLOW[i] for i in [1,4,6,9]]
TAU = [.020,.065,.050]


def generate(bench,seed,taus=TAU):
    state = bench.reset(seed)
    origin = state[0].xpos[bench.root,:2].copy()
    rot = state[0].xmat[bench.root].reshape(3,3)
    yaw = np.arctan2(rot[1,0],rot[0,0])
    basis = np.array([[np.cos(yaw),-np.sin(yaw)],[np.sin(yaw),np.cos(yaw)]])
    packets,waypoints,errors = [],[],[]
    for tau in taus:
        bench.m.geom_solref[bench.floor] = [tau,1]
        bench.restore(state)
        approach,signals = bench.run((.2,0,0),25)
        packets.append(np.sqrt(np.mean(signals**2,axis=0)))
        root = bench.snapshot()
        for u in COMMANDS:
            bench.restore(root)
            a,_ = bench.run(u,20)
            waypoints.append(((a[-1,:2]-origin)@basis)[0])
            first = bench.snapshot()
            for v in COMMANDS:
                bench.restore(first)
                b,_ = bench.run(v,30)
                second = bench.snapshot()
                for w in COMMANDS:
                    bench.restore(second)
                    c,_ = bench.run(w,30)
                    hold,_ = bench.run((0,0,0),25)
                    xy = ((hold[-10:,:2]-origin)@basis).round(8)
                    angle = hold[-10:,2]-yaw
                    angle = np.arctan2(np.sin(angle),np.cos(angle)).round(8)-np.deg2rad(25)
                    errors.append([np.linalg.norm(xy-[.15,.04],axis=1).max(),
                                   np.abs(np.arctan2(np.sin(angle),np.cos(angle))).max(),
                                   min(h[:,3].min() for h in (approach,a,b,c,hold))])
    return np.array(packets),np.array(waypoints).reshape(len(taus),4),np.array(errors).reshape(len(taus),64,3)


if __name__=='__main__':
    rl,walk,worker,out = sys.argv[1:]
    with contextlib.redirect_stdout(sys.stderr):
        bench = sim.Bench(Path(rl).resolve(),Path(walk).resolve())
    seeds = np.arange(2026121900+int(worker),2026121996,8)
    rows = []
    for seed in seeds:
        rows.append(generate(bench,int(seed)))
        print(seed,flush=True)
    x,mid,errors = map(np.array,zip(*rows))
    np.savez_compressed(out,seeds=seeds,x=x,mid=mid,errors=errors)
