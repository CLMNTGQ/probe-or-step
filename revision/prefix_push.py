"""Generate paired development packet draws from the recorded analytic model."""
from pilot import p,rng
import numpy as np

def packets():
    noise = rng(120).normal(size=(1024,2,3))*p.SIGMA
    return np.stack([p.generate_bank(p.MODES[p.MODES[:,0]==mass])[None,:,1,:3]+noise
                     for mass in [.80,1.12]])

if __name__=='__main__':
    a = packets()
    assert a.shape==(2,1024,2,3) and np.isfinite(a).all()
    print('free drive acceleration and paid packet generated',a.shape)
