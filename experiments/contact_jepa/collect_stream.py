"""One executed continuation per observation on uninterrupted random trajectories."""
from pathlib import Path
import sys
import numpy as np
from route import Bench, current, relative, FIRST, ACTIONS, CONDITIONS, schedule
from network import WINDOWS


def collect(bench,seed,friction):
    rng = np.random.default_rng(seed+5700)
    bench.p.body_cmd[:] = 0
    bench.m.geom_friction[bench.floor] = friction
    bench.reset(seed)
    if seed<35000:
        k = seed%4
        regimes = [CONDITIONS[k]]*16
        if seed%8>=4:
            i,j = int(rng.integers(4,7)),int(rng.integers(10,13))
            regimes = regimes[:i]+[CONDITIONS[k^2]]*(j-i)+[CONDITIONS[k^1]]*(16-j)
    else:
        regimes = schedule(seed-4000)
    packets,targets,actions,up = [],[],[],[]
    for tau,scale in regimes:
        bench.m.geom_solref[bench.floor] = [tau/1000,1.]
        bench.m.geom_friction[bench.floor,0] = friction[0]*scale
        origin = current(bench)
        g,a = int(rng.integers(4)),int(rng.integers(10))
        ticks,length = (15,25)[g//2],(50,60)[a//5]
        cmd,roll = FIRST[g%2]
        signals = []

        def record(_):
            signals.append([*bench.p.get_base_ang_vel(), *bench.p.get_joint_pos_relative(),
                            *bench.p.get_joint_vel()])

        bench.record_tick = record
        bench.p.body_cmd[3] = roll
        initial,_ = bench.run(cmd,ticks)
        bench.p.body_cmd[:] = 0
        bench.record_tick = None
        pose = np.r_[relative(origin,initial[-1,:3]),initial[-1,3]]
        trace = np.log(np.maximum(1e-8,np.sqrt(np.mean(np.square(signals[-20:]),axis=0))))
        packets.append(np.r_[pose,trace])
        move,_ = bench.run(ACTIONS[a%5],length)
        hold,_ = bench.run((0,0,0),110-ticks-length)
        path = np.concatenate([initial,move,hold])
        path[:,:3] = relative(origin,path[:,:3])
        targets.append([path[t-10:t].mean(0) for t in WINDOWS])
        actions.append([g,a])
        up.append(path[:,3].min())
    bench.m.geom_friction[bench.floor] = friction
    return dict(packets=packets,targets=targets,actions=actions,up=up)


if __name__ == '__main__':
    _,rl,walk,out,shard,count = sys.argv
    bench = Bench(Path(rl).resolve(),Path(walk))
    friction = bench.m.geom_friction[bench.floor].copy()
    seeds = [*range(34000,34064),*range(35000,35024)]
    for seed in seeds[int(shard)::int(count)]:
        np.savez_compressed(Path(out)/f'{seed}.npz',**collect(bench,seed,friction))
