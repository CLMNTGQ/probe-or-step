"""Integrity checks only. Requires the recovery simulator environment."""
from pathlib import Path
import sys
import contextlib
import numpy as np
from memory_generate import Bench, sample
from memory_load import initial, pulse


def state(b,seed,h):
    b.load = initial(h)
    d, damp, fric, last, delay, target, torque, ts, _, _ = b.reset(seed)
    return (d.qpos,d.qvel,d.act,d.ctrl,d.qacc_warmstart,d.time,damp,fric,last,
            delay.command,delay.history,target,torque,ts,delay.rng.bit_generator.state)


def same(a,b):
    assert len(a)==len(b) and all(np.array_equal(x,y) for x,y in zip(a,b))


def check():
    for mass in (.8,1.12):
        ref = pulse(mass,0,'clear')
        for h in range(2):
            for mode in ('clear','rest'):
                assert initial(h,mode)==0
                same(ref,pulse(mass,h,mode))
    print('Push controls matched for both masses and histories')
    with contextlib.redirect_stdout(sys.stderr):
        b = Bench(*[Path(a).resolve() for a in sys.argv[1:]])
    with np.load('revision/memory.npz') as data:
        for seed in data['seeds']:
            same(state(b,int(seed),0),state(b,int(seed),1))
        print('Matched all pre-approach states and queues',len(data['seeds']))
        ref = sample(b,2026122100,0,'clear')
        for h in range(2):
            for mode in ('clear','rest'):
                same(ref,sample(b,2026122100,h,mode))
        print('Walk equilibrium matched for both histories')
        for i in [0,32]:
            for h in range(2):
                same(sample(b,int(data['seeds'][i]),h),
                     [data[k][i,h] for k in ('trace','mid','errors')])
            print('Replay matched',data['seeds'][i])


if __name__=='__main__':
    check()
