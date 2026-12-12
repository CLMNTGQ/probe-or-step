"""Diagnostic only. Extend the candidate parameters without changing resolution."""
from itertools import product
from pathlib import Path
import sys
import json
import numpy as np
from hybrid_physics import LOW,HIGH,physics,grid,MODELS,COHORTS,fitted,response
from hybrid_plan import proposal,contexts,evaluate
from hybrid_score import crossed,policy


def wider():
    axis = LOW+((np.arange(-11,32)[:,None]+.5)/21)*(HIGH-LOW)
    pairs = np.array(list(product(*axis.T)))
    assert np.array_equal(pairs.reshape(43,43,2)[11:32,11:32].reshape(-1,2),grid(21))
    return pairs


def run(i,folder,cache):
    data = np.load(folder/'models.npz')
    first = proposal(cache,i)
    extended = wider()
    banks = dict(nominal=physics(extended,0),scalar=physics(extended,float(data['beta'])))
    for key in ('residual','jepa'):
        model,seed = fitted(i,key=='jepa')
        assert seed==data[f'seed{i}']
        assert np.array_equal(response(model,grid(21))[0],data[f'{key}{i}_21'])
        wide,_ = response(model,extended)
        assert np.allclose(wide.reshape(43,43,8,3)[11:32,11:32].reshape(-1,8,3),data[f'{key}{i}_21'],atol=1e-6)
        banks[key] = wide
    result = {}
    for cohort,beta in COHORTS.items():
        modes = data['inside' if cohort=='interior' else 'outside']
        assert ((modes>=extended.min(0))&(modes<=extended.max(0))).all()
        truth = physics(modes,beta)
        ctx = contexts(truth,data['noise'],first)
        result[cohort+'_first'] = ctx[0]
        banks['exact'] = physics(extended,beta)
        for k,bank in banks.items():
            vals = evaluate(bank,truth,ctx,64)
            for field,value in vals.items():
                result[f'{cohort}_{k}_{field}'] = value
        print(i,cohort,flush=True)
    np.savez_compressed(folder/f'wide{i}.npz',**result)


def summarize(old,new):
    interval = crossed(32,210)
    res = {}
    for cohort in COHORTS:
        assert np.array_equal(old[cohort+'_first'],new[cohort+'_first'])
        def get(a,prefix):
            return policy(a[prefix+'_hit'],a[prefix+'_forecast'])
        rows = {}
        values = {}
        for k in MODELS:
            baseline = get(old,f'{cohort}_21_64_{k}')
            q = get(new,f'{cohort}_{k}')
            u = values[k] = q['utility']
            def delta(x):
                return interval((u-x).mean(2))
            rows[k] = dict(net=u.mean(),always=q['always'].mean(),never=q['never'].mean(),
                           rate=q['take'].mean(),change=delta(baseline['utility']),
                           vs_never=delta(q['never']),vs_always=delta(q['always']))
        res[cohort] = dict(results=rows,
            jepa_over_residual=interval((values['jepa']-values['residual']).mean(2)))
    return res


if __name__=='__main__':
    if sys.argv[1]=='report':
        if len(sys.argv)==5:
            rows = [np.load(Path(sys.argv[4])/f'wide{i}.npz') for i in range(5)]
            with open(sys.argv[3],'xb') as f:
                np.savez_compressed(f,**{k:np.stack([r[k] for r in rows]) for k in rows[0].files})
        with np.load(sys.argv[2]) as old, np.load(sys.argv[3]) as new:
            print(json.dumps(summarize(old,new),indent=2,allow_nan=False))
    else:
        run(int(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]))
