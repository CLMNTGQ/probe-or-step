"""Recover training windows and collect a separate paired development shift."""
import contextlib
import sys
from pathlib import Path
import numpy as np
from recovery_generate import generate, sim, COMMANDS

TAU = (.020,.065,.035,.080)


class Bench(sim.Bench):
    def run(self, cmd, ticks):
        pose, x = super().run(cmd,ticks)
        if cmd == (.2,0,0):
            self.trace.append(x)
            self.stage = 0
        elif cmd in COMMANDS:
            # One traversal is made in lexicographic depth-first order.
            # A hold closes a leaf. The next level follows the leaf count.
            if ticks==20:
                self.stage = 1
            elif self.stage==1 or (self.stage==3 and len(self.windows[2])%4==0):
                self.stage = 2
            else:
                self.stage = 3
            k = self.stage-1
            assert cmd==COMMANDS[len(self.windows[k])%4]
            self.windows[k].append(x[-5:])
        return pose,x


def sample(b,seed,taus):
    b.trace,b.windows = [],[[],[],[]]
    _,_,errors = generate(b,seed,taus)
    out = dict(trace=np.array(b.trace,dtype='f4'),errors=errors)
    for k,w in enumerate(b.windows,1):
        out[f'w{k}'] = np.array(w,dtype='f4').reshape(len(taus),4**k,5,4)
    return out


if __name__=='__main__':
    rl,walk,worker,out = sys.argv[1:]
    with contextlib.redirect_stdout(sys.stderr):
        b = Bench(Path(rl).resolve(),Path(walk).resolve())
    i = int(worker)
    old = np.load('revision/recovery.npz')
    pre = np.load('revision/prefix.npz')
    def train(j):
        a = sample(b,2026121900+j,TAU[:2])
        assert np.array_equal(old['errors'][j,:2],a['errors'])
        assert np.array_equal(pre['trace'][j,:2].astype('f4'),a['trace'])
        return a
    if i<0:
        train(0)
        print('training replay passed')
        sys.exit()
    bank = {}
    for key,count in [('fit',48),('val',32)]:
        rows = []
        for j in range(i,count,8):
            rows.append(train(j) if key=='fit' else sample(b,2026122200+j,TAU))
            print(key,j,flush=True)
        for field in rows[0]:
            bank[key+'_'+field] = np.stack([r[field] for r in rows])
    np.savez_compressed(out,**bank)
