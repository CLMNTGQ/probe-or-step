"""One fixed design winner on independent development validation resets."""
import gzip
import json
from itertools import product

import numpy as np
from approach_score import paired, controls
from match import design
from pilot import gates, pilot, power, w


def read(stage,speeds):
    path,start = (('match',2026121400) if stage=='design' else
                  ('matched_validation',2026121432))
    with gzip.open('revision/'+path+'.jsonl.gz','rt') as f:
        rows = [r for r in map(json.loads,f) if r['branch'] in speeds]
    g = {(r['seed'],r['branch'],r['support'],r['action']):r for r in rows}
    keys = list(product(range(start,start+32),speeds,w.SUPPORTS,range(16)))
    assert len(rows)==len(g)==len(keys) and set(g)==set(keys)
    def field(name):
        a = np.array([g[k][name] for k in keys])
        assert np.isfinite(a).all()
        return a.reshape(32,2,2,16,*a.shape[1:])
    feat,end = field('feature'),field('endpoint')
    for a in [feat,end]:
        assert np.all(a==a[:,:,:,:1])
    y = w.outcome((None,field('dwell'),field('fallen')),w.DESIGN['goals']['turn25'],1,10)
    return np.log(feat[:,:,:,0].clip(1e-8)),y,end[:,:,:,0]


if __name__ == '__main__':
    controls()
    speeds = ['0.2',design()['selected']]
    assert speeds[1] is not None
    x,y,end = [np.concatenate(a) for a in zip(read('design',speeds),read('validation',speeds))]
    dist = np.linalg.norm(end[32:,0]-end[32:,1],axis=-1).mean()
    oracle = y[32:].mean(0).max(-1)
    gap = abs(oracle[0].mean()-oracle[1].mean())
    result = dict(speeds=speeds,oracle_by_support=oracle.tolist(),separation_m=dist,
                  gap=gap,matched=bool(dist>=.001 and gap<=.05))
    for i,(name,loss) in enumerate([('native',[0,0]),('intermittent',[.6,.1])]):
        lost = np.array(loss)
        r = result[name] = gates(x,y,32,lost)
        r.update(paired(x,y,lost,54+i))
        assert np.isclose(r['gross']-.01,r['net'][0])
        d,c = pilot(x,y,32,lost,50+i)
        r['precision'] = power(d,c,52+i)
    print(json.dumps(result,indent=2,allow_nan=False))
