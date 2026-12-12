"""Synthetic load history, carried between commands."""
import numpy as np


def update(q,intensity):
    return .5*(q+intensity)


def initial(history,control='live'):
    q=0
    for a in ((1,.2,0),(.2,1,0))[history]:
        q=update(q,a)
    if control=='clear':
        q=0
    if control=='rest':
        q*=.5**40
    return q if q>=1e-11 else 0.


def pulse(mass,h,control='live'):
    from pilot import p
    from itertools import product
    friction=np.array([.14,.23])[:,None]
    seq=np.array(list(product(range(7),repeat=3)))
    q=initial(h,control)
    for i,commands in enumerate([np.ones(len(seq),int),*seq.T]):
        act=p.COMMANDS[commands]
        modes=np.empty((2,len(seq),2))
        modes[...,0]=mass
        modes[...,1]=friction+.08*q
        outcome=p.physics(modes.reshape(-1,2),np.tile(act,(2,1))).reshape(2,-1,4)
        if i==0:
            packet=outcome[:,0,:3]
            pos=outcome[...,0]
        else:
            pos=pos+outcome[...,0]
        if i==1:
            mid=pos.reshape(2,7,49)
            assert np.allclose(mid,mid[:,:,:1])
        q=update(q,np.abs(act[:,0])/5.4)
    return packet,mid[:,:,0],pos


if __name__=='__main__':
    for mass in [.8,1.12]:
        for h in range(2):
            for a,b in zip(pulse(mass,h,'clear'),pulse(mass,1-h,'rest')):
                assert np.array_equal(a,b)
        print(mass, [initial(h) for h in range(2)], np.mean(abs(pulse(mass,0)[2]-pulse(mass,1)[2])))
