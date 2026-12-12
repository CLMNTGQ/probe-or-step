"""Re-run a subset without any stored simulator snapshots."""
import contextlib
import sys
from pathlib import Path
import numpy as np
from recovery_generate import sim,COMMANDS
from consequence_generate import TAU


def check(b,d,split,j,tau,s,u,v,w):
    seed = (2026121900 if split=='fit' else 2026122200)+j
    state = b.reset(seed)
    origin = state[0].xpos[b.root,:2].copy()
    mat = state[0].xmat[b.root].reshape(3,3)
    yaw = np.arctan2(mat[1,0],mat[0,0])
    basis = np.array([[np.cos(yaw),-np.sin(yaw)],[np.sin(yaw),np.cos(yaw)]])
    b.m.geom_solref[b.floor] = [tau,1]
    poses,signals = [],[]
    for cmd,ticks in [(sim.FIRST['direct'],25),(COMMANDS[u],20),(sim.FIRST['probe'],5),
                      (COMMANDS[v],30),(COMMANDS[w],30),((0,0,0),25)]:
        path,x = b.run(cmd,ticks)
        poses.append(path)
        signals.append(x[-5:].astype('f4'))
    for i,(name,indices) in enumerate([('extra',(j,s,u)),('second',(j,s,u,v)),('third',(j,s,u,v*4+w))]):
        assert np.array_equal(d[split+'_'+name][indices],signals[i+2])
    path = np.concatenate(poses)
    xy = ((path[-10:,:2]-origin)@basis).round(8)
    rot = path[-10:,2]-yaw
    rot = np.arctan2(np.sin(rot),np.cos(rot)).round(8)-np.deg2rad(25)
    errors = [np.linalg.norm(xy-[.15,.04],axis=1).max(),
              abs(np.arctan2(np.sin(rot),np.cos(rot))).max(),path[:,3].min()]
    assert np.array_equal(d[split+'_errors'][j,s,u,v*4+w],errors)


if __name__=='__main__':
    with contextlib.redirect_stdout(sys.stderr):
        b = sim.Bench(*[Path(a).resolve() for a in sys.argv[1:]])
    with np.load('revision/branches.npz') as data:
        d = {k:data[k] for k in data.files}
    for split,j in [('fit',0),('val',0),('val',31)]:
        for s,tau in enumerate(TAU[:2] if split=='fit' else TAU):
            for u,v,w in [(0,0,0),(1,3,2),(2,1,3),(3,3,3)]:
                check(b,d,split,j,tau,s,u,v,w)
        print(split,j,'matched')
