"""One response only, aligned with the previous development replay."""
import numpy as np
from consequence_data import p, rng, walk, push


def load(task):
    x,y,future,v,truth = (walk if task=='walk' else push)()
    if task=='walk':
        with np.load('revision/consequences.npz') as raw:
            w = raw['val_w1']
    else:
        bank = p.generate_bank(np.vstack([p.MODES,p.UNSEEN]))
        noise = rng(161).normal(size=(len(v),4,3))*p.SIGMA
        assert np.array_equal(v[:,:,0],bank[None,:,1,:3]+noise[:,None,0])
        w = (bank[None,:,:7,None,:3]+noise[:,None,1,None,None,:]).astype('f4')
    size = y[0].shape[-1]
    assert w.shape[:3]==(*v.shape[:2],size) and np.isfinite(w).all()
    return x,future[0],y[-1].reshape(*x.shape[:2],size,-1),v,w,truth[-1].reshape(*v.shape[:2],size,-1)
