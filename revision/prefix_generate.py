import sys
import contextlib
import numpy as np
from pathlib import Path
from recovery_generate import sim,TAU,generate


class Bench(sim.Bench):
    def reset(self,seed):
        self.trace = []
        self.shift = seed>=2026122016
        return super().reset(seed)

    def run(self,cmd,ticks):
        if self.shift:
            self.p.bam_delay.min_lag = 4
        pose,signal = super().run(cmd,ticks)
        if cmd==(.2,0,0) and ticks==25:
            self.trace.append(signal.copy())
        return pose,signal


def prefix(bench,seed):
    state = bench.reset(seed)
    for tau in TAU:
        bench.m.geom_solref[bench.floor] = [tau,1]
        bench.restore(state)
        bench.run((.2,0,0),25)
    return np.array(bench.trace)


if __name__=='__main__':
    rl,walk,worker,out = sys.argv[1:]
    with contextlib.redirect_stdout(sys.stderr):
        b = Bench(Path(rl).resolve(),Path(walk).resolve())
    i = int(worker)
    traces = [prefix(b,s) for s in range(2026121900+i,2026121948,8)]
    bank = []
    for s in range(2026122000+i,2026122032,8):
        bank.append(generate(b,s))
        traces.append(np.array(b.trace))
    x,mid,errors = map(np.array,zip(*bank))
    np.savez_compressed(out,x=x,mid=mid,errors=errors,trace=traces)
