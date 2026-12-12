"""Synthetic floor relaxation intervention. State is included in each snapshot."""
import sys
import contextlib
from pathlib import Path
import numpy as np
import recovery_generate as rg
from memory_load import initial,update

TAU=[.020,.065]


class Bench(rg.sim.Bench):
    q=0.
    base=.02

    def snapshot(self):
        return (*super().snapshot(),self.q,self.base)

    def restore(self,state):
        super().restore(state[:-2])
        self.q,self.base=state[-2:]

    def run(self,cmd,ticks):
        if ticks>30:  # nominal settling
            return super().run(cmd,ticks)
        if cmd==(.2,0,0):
            self.base=float(self.m.geom_solref[self.floor,0])
            self.q=self.load
        if cmd!=(0,0,0):
            self.m.geom_solref[self.floor]=[self.base+.02*self.q,1]
        pose,signals=super().run(cmd,ticks)
        if cmd==(.2,0,0):
            self.records.append(signals.copy())
        if cmd!=(0,0,0):
            self.q=update(self.q,abs(cmd[0])/.27)
        return pose,signals


def sample(b,seed,h,control='live'):
    b.load=initial(h,control)
    b.records=[]
    _,mid,e=rg.generate(b,seed,TAU)
    return np.array(b.records),mid,e


if __name__=='__main__':
    rl,walk,worker,out=sys.argv[1:]
    with contextlib.redirect_stdout(sys.stderr):
        b=Bench(Path(rl).resolve(),Path(walk).resolve())
    i=int(worker)
    if i<0:
        rows=[sample(b,2026122100,0,'clear'),sample(b,2026122100,1,'rest')]
        assert all(np.array_equal(a,c) for a,c in zip(*rows))
        print('matched equilibrium')
    else:
        seeds=np.arange(2026122100+i,2026122164,8)
        rows=[]
        for seed in seeds:
            rows.append([sample(b,int(seed),h) for h in (0,1)])
            print(seed,flush=True)
        trace,mid,errors=[np.array([[v[j] for v in row] for row in rows]) for j in range(3)]
        np.savez_compressed(out,seeds=seeds,trace=trace,mid=mid,errors=errors)
