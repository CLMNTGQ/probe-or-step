"""Integrity checks, plus optional independent open-loop walking replays."""
import sys
import contextlib
from pathlib import Path
from itertools import product
import numpy as np
from consequence_data import p,walk,push,labels,metrics,baselines


def validate():
    for task,bank in [('walk',walk()),('push',push())]:
        x,y,w,v,truth = bank
        size = y[0].shape[-1]
        assert all(np.isfinite(a).all() for a in [x,v,*w])
        for a,b in [(x,y),(v,truth)]:
            for k,t in enumerate(b,1):
                assert t.shape==(*a.shape[:2],size**k)
                if k<3:
                    assert np.array_equal(t,b[k].reshape(*t.shape,size).any(-1))
        # Privileged perfect predictor and uninformative constant control.
        perfect = metrics([a.astype(float) for a in truth],truth)
        assert not perfect[...,:3].any()
        assert np.array_equal(perfect[...,-1],truth[-1].any(-1))
        chance = metrics([np.full(a.shape,.5) for a in truth],truth)
        assert np.all(chance[...,:3]==.25)
        for model in baselines(task,x,y,v).values():
            m = metrics(model,truth)
            assert np.all(m[...,3]<=m[...,4]) and np.all(m[...,4]+m[...,5]<=1)
        if task=='push':
            modes = np.vstack([p.MODES,p.UNSEEN])
            table = p.generate_bank(modes)
            for i,seq in enumerate(product(range(7),repeat=3)):
                pos = table[:,[1,*seq],0].sum(1)
                assert np.array_equal(truth[-1][0,:,i],abs(pos-.13)<=p.RADIUS)
        print(task,'prefixes and controls passed')


def replay(rl,policy):
    from recovery_generate import sim,COMMANDS
    from consequence_generate import TAU
    with contextlib.redirect_stdout(sys.stderr):
        b = sim.Bench(Path(rl).resolve(),Path(policy).resolve())
    with np.load('revision/consequences.npz') as data:
        for part,j in [('fit',0),('val',0),('val',31)]:
            seed = int(data[part+'_ids'][j])
            for s in range(data[part+'_trace'].shape[1]):
                for seq in [(0,0,0),(1,3,2),(3,2,1),(3,3,3)]:
                    b.reset(seed)
                    b.m.geom_solref[b.floor] = [TAU[s],1]
                    _,x = b.run((.2,0,0),25)
                    assert np.array_equal(x.astype('f4'),data[part+'_trace'][j,s])
                    idx = 0
                    for k,u in enumerate(seq,1):
                        idx = idx*4+u
                        _,x = b.run(COMMANDS[u],20 if k==1 else 30)
                        assert np.array_equal(x[-5:].astype('f4'),data[f'{part}_w{k}'][j,s,idx])
            print(seed,'open-loop windows matched')


if __name__=='__main__':
    validate()
    if len(sys.argv)>1:
        replay(*sys.argv[1:])
