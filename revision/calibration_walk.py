"""One row per independent start. Keep trajectories outside the compact archive."""
import os
import sys
import time
from itertools import combinations
from pathlib import Path
import numpy as np
from microduck.rollouts import Bench

base = [(.21,0,.65), (.23,0,.55), (.23,0,.75), (.25,0,.65)]
commands = base.copy()
for x,y in combinations(base,2):
    midpoint = tuple(np.round((np.array(x)+y)/2, 8))
    if midpoint not in commands:
        commands.append(midpoint)
assert len(commands)==9
probes = [None,(0,0,1),(0,0,-1)]
hold = (0,0,0)


def approach(b,j):
    b.reset(2026122400+j)
    origin = b.d.xpos[b.root,:2].copy()
    mat = b.d.xmat[b.root].reshape(3,3)
    yaw = np.arctan2(mat[1,0],mat[0,0])
    p,x = b.run((.2,0,0),25)
    q,y = b.run(base[j%4],20)
    return origin,yaw,np.vstack([p,q]),np.vstack([x,y])


def scaled(c,g):
    return c[0],0,c[2]*g


def sample(b,j):
    origin,yaw,pre,hist = approach(b,j)
    basis = np.array([[np.cos(yaw),-np.sin(yaw)],[np.sin(yaw),np.cos(yaw)]])
    common = b.snapshot()
    poses = np.empty((2,3,9,9,135,4))
    z = np.empty((2,2,5,4))
    for w,g in enumerate((.6,1.4)):
        for a,p in enumerate(probes):
            b.restore(common)
            begin = pre
            if a:
                move,z[w,a-1] = b.run(scaled(p,g),5)
                begin = np.vstack([pre,move])
            fork = b.snapshot()
            for u,first in enumerate(commands):
                b.restore(fork)
                mid,_ = b.run(scaled(first,g),30)
                last = b.snapshot()
                for v,second in enumerate(commands):
                    b.restore(last)
                    end,_ = b.run(scaled(second,g),30)
                    final,_ = b.run(hold,25)
                    # Pad direct by repeating the terminal pose at the beginning
                    # of the array only. The final ten samples remain unchanged.
                    poses[w,a,u,v] = np.vstack(([final[-1]]*5 if not a else [])+[begin,mid,end,final])
    terminal = poses[..., -10:, :]
    xy = ((terminal[...,:2]-origin)@basis).round(8)
    angle = terminal[...,2]-yaw
    angle = np.arctan2(np.sin(angle),np.cos(angle)).round(8)-np.deg2rad(25)
    errors = np.stack([np.linalg.norm(xy-[.15,.04],axis=-1).max(-1),
                       np.abs(np.arctan2(np.sin(angle),np.cos(angle))).max(-1),
                       poses[...,3].min(-1)],-1)
    assert np.isfinite(poses).all() and np.isfinite(z).all()
    return dict(seed=2026122400+j,history=hist,signal=z,errors=errors,poses=poses)


def replay(b,j,data):
    for w,g in enumerate((.6,1.4)):
        for a,p in enumerate(probes):
            for u,v in [(0,3),(8,4)]:
                _,_,pre,hist = approach(b,j)
                np.testing.assert_array_equal(hist,data['history'])
                path = [pre]
                if a:
                    move,obs = b.run(scaled(p,g),5)
                    np.testing.assert_array_equal(obs,data['signal'][w,a-1])
                    path.append(move)
                for c,t in [(commands[u],30),(commands[v],30),(hold,25)]:
                    path.append(b.run(scaled(c,g),t)[0])
                np.testing.assert_array_equal(np.vstack(path),data['poses'][w,a,u,v,0 if a else 5:])


if __name__=='__main__':
    dest = Path(sys.argv[1])
    bench = Bench(Path(os.environ['RL']).resolve(),Path(os.environ['WALK']).resolve())
    for j in range(int(sys.argv[2]),64,int(sys.argv[3])):
        start = time.monotonic()
        row = sample(bench,j)
        if j in (0,31,32,63):
            replay(bench,j,row)
        with (dest/f'{j}.npz').open('xb') as f:
            np.savez_compressed(f,**row)
        print('completed',j,time.monotonic()-start,flush=True)
