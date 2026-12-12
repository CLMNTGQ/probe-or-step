"""Exploratory design. Validation requires a design match."""
import contextlib
import gzip
import json
import sys
from itertools import product
from pathlib import Path
import numpy as np

SPEEDS = ['0.2','0.18','0.19','0.21','0.22']


def design():
    from pilot import w
    with gzip.open('revision/match.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    keys = list(product(range(2026121400,2026121432),SPEEDS,w.SUPPORTS,range(16)))
    g = {(r['seed'],r['branch'],r['support'],r['action']):r for r in rows}
    assert len(rows)==len(g)==len(keys) and set(g)==set(keys)
    def field(name):
        a = np.array([g[k][name] for k in keys])
        assert np.isfinite(a).all()
        return a.reshape(32,5,2,16,*a.shape[1:])
    y = w.outcome((None,field('dwell'),field('fallen')),w.DESIGN['goals']['turn25'],1,10)
    oracle = y.mean(0).max(-1).mean(1)
    end = field('endpoint')
    assert np.all(end==end[:,:,:,:1])
    dist = np.linalg.norm(end-end[:,:1],axis=-1).mean((0,2,3))
    gap = abs(oracle-oracle[0])
    ok = [j for j in range(1,5) if gap[j]<=.05 and dist[j]>=.001]
    pick = SPEEDS[min(ok,key=lambda j:(gap[j],-dist[j]))] if ok else None
    return dict(speeds=SPEEDS,oracle=oracle.tolist(),separation_m=dist.tolist(),selected=pick)


if __name__ == '__main__':
    if len(sys.argv)==1:
        print(json.dumps(design(),indent=2))
    else:
        from approach import sim, Approach
        rl,walk,start,stride,stage = sys.argv[1:]
        assert stage in ('design','validation')
        speeds = SPEEDS if stage=='design' else [SPEEDS[0],design()['selected']]
        if None in speeds:
            raise ValueError('No matched pair')
        sim.FIRST = {s:(float(s),0,0) for s in speeds}
        with contextlib.redirect_stdout(sys.stderr):
            bench = Approach(Path(rl).resolve(),Path(walk).resolve())
        for i in range(int(start),32,int(stride)):
            for row in bench.sample(2026121400+i+32*(stage=='validation')):
                row['endpoint'] = bench.endpoint
                print(json.dumps(row,separators=(',',':'),allow_nan=False),flush=True)
