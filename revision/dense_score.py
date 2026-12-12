"""Score only the prespecified 64 development resets."""
import gzip
import json
from itertools import product

import numpy as np
from pilot import gates, pilot, power, rank, summary, w


def load():
    with gzip.open('revision/dense.jsonl.gz','rt') as f:
        rows = list(map(json.loads, f))
    g = {(r['seed'],r['branch'],r['support'],r['action']):r for r in rows}
    keys = list(product(range(2026121200,2026121264),w.BRANCHES,w.SUPPORTS,range(16)))
    assert len(rows)==len(g)==len(keys) and set(g)==set(keys)
    def field(name):
        a = np.array([g[k][name] for k in keys])
        return a.reshape(64,2,2,16,*a.shape[1:])
    feat = field('feature')
    assert np.all(feat == feat[:,:,:,:1])
    x = np.log(feat[:,:,:,0].clip(1e-8))
    dwell = field('dwell')
    assert np.isfinite(dwell).all() and np.isfinite(x).all()
    return x, (x,dwell,field('fallen'))


if __name__ == '__main__':
    x, data = load()
    opts = list(product([1,1.5,2,3,4],[5,10]))
    def outcome(o):
        return w.outcome(data,w.DESIGN['goals']['turn25'],*o)
    choice = max(opts,key=lambda o:rank(outcome(o)[:32].mean(0)))
    y = outcome(choice)
    result = dict(choice=choice,design=[(o,rank(outcome(o)[:32].mean(0))) for o in opts])
    for h,(label,lost) in enumerate([('native',np.zeros(2)),('intermittent',np.array([.6,.1]))]):
        r = result[label] = gates(x,y,32,lost)
        d, counts = pilot(x,y,32,lost,14+h)
        r['precision'] = power(d,counts,24+h)
    print(json.dumps(result,indent=2,allow_nan=False))
