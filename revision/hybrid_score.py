"""Paired scoring. Model, fit, physical pair and draw remain separate."""
from pathlib import Path
import sys
import json
import numpy as np
from hybrid_plan import MODELS,COHORTS,PRICE,CONTROLS
from hybrid_physics import physics,p,rng,grid


def pack(folder,dest):
    with np.load(folder/'models.npz') as data:
        metrics = {k:data[k] for k in data.files if not k.endswith(('21','41'))}
    for i in range(5):
        with np.load(folder/f'fit{i}.npz') as row:
            for k in row.files:
                metrics.setdefault(k,[]).append(row[k])
    with open(dest,'xb') as f:
        np.savez_compressed(f,**metrics)


def crossed(n,stream):
    gen = rng(stream)
    pairs = gen.multinomial(n,np.full(n,1/n),size=5000)/n
    fits = gen.multinomial(5,np.full(5,.2),size=5000)/5
    def interval(x):
        assert x.shape==(5,n)
        vals = 100*((pairs@x.T)*fits).sum(1)
        return [100*x.mean(),*np.quantile(vals,[.025,.975])]
    return interval


def replication(d):
    interval = crossed(512,211)
    a = d['repeat_hit'].astype(float)
    direct,blind,extra = np.moveaxis(a,-1,0)
    return dict(raw=a.mean((0,1,2)).tolist(),by_pair=a.mean((0,2)).tolist(),
                sensor=interval((extra-blind).mean(1)),
                net=interval((extra-PRICE-direct).mean(1)),
                hidden=interval((blind-PRICE-direct).mean(1)))


def errors(d,tag,beta):
    group = 'train' if tag=='train' else 'inside' if tag=='interior' else 'outside'
    pairs = grid(6) if tag=='train' else d[group]
    truth = physics(pairs,beta)
    results = {}
    for model in MODELS:
        if model in ('residual','jepa'):
            out = np.stack([d[f'{model}{i}_{group}'] for i in range(5)])
        else:
            b = dict(nominal=0.,exact=beta,scalar=float(d['beta']))[model]
            out = physics(pairs,b)[None]
        e = out-truth
        results[model] = dict(mm=1000*np.sqrt(np.mean(e[...,0]**2)),
                              packet=np.sqrt(np.mean((e/p.SIGMA)**2)))
    return results


def policy(hit,forecast):
    direct,blind,extra = np.moveaxis(hit.astype(float),-1,0)
    gain = forecast[...,2]-forecast[...,0]-PRICE
    take = gain>0
    return dict(take=take,success=np.where(take,extra,direct),utility=np.where(take,extra-PRICE,direct),
                always=extra-PRICE,never=direct,hidden=blind-PRICE,
                sensor=(extra-blind)*take,estimate=gain,actual=extra-PRICE-direct,
                predicted_info=forecast[...,2]-forecast[...,1])


def summarize(d,tag):
    def policies(n,b,small):
        result = {}
        for name in MODELS:
            prefix = f'{tag}_{n}_{b}_{name}'
            v = policy(d[prefix+'_hit'],d[prefix+'_forecast'])
            result[name] = {k:x[:,:8,:4] if small else x for k,x in v.items()}
        return result
    pol = policies(21,64,False)
    interval = crossed(32,210)
    def paired(x):
        return interval(x.mean(2))
    info = {}
    common = {}
    exact = pol['exact']
    for name,q in pol.items():
        u = q['utility']
        common[name] = np.where(q['take'],exact['always'],exact['never'])
        info[name] = dict(utility=u.mean(),always=q['always'].mean(),never=q['never'].mean(),
                          success=q['success'].mean(),rate=q['take'].mean(),
                          over_always=paired(u-q['always']),over_never=paired(u-q['never']),
                          selected_info=paired(q['sensor']),common=common[name].mean(),
                          full_probe_gain=paired(q['actual']),
                          forecast=q['estimate'].mean(),predicted_information=q['predicted_info'].mean(),
                          by_fit=u.mean((1,2)).tolist(),
                          by_setting=u.mean((0,2)).tolist())
    vs = {k:paired(pol['jepa']['utility']-v['utility']) for k,v in pol.items() if k!='jepa'}
    common_vs = {k:paired(common['jepa']-v) for k,v in common.items() if k!='jepa'}
    controls = {}
    for n,b in CONTROLS:
        alt = policies(n,b,True)
        a = alt['jepa']
        controls[f'{n}x{b}'] = dict(net=a['utility'].mean(),rate=a['take'].mean(),
              decision_flip=np.mean(a['take']!=pol['jepa']['take'][:,:8,:4]),
              gap=100*(a['utility']-alt['residual']['utility']).mean(),
              over_never=100*(a['utility']-a['never']).mean(),
              over_always=100*(a['utility']-a['always']).mean())
    j = info['jepa']
    checks = dict(comparators=all(vs[k][0]>=1 and vs[k][1]>0 for k in ('nominal','scalar','residual')),
                  fixed=all(j[k][0]>=1 and j[k][1]>0 for k in ('over_always','over_never')),
                  sensor=j['selected_info'][1]>0,
                  sensitivity=all(c['gap']*vs['residual'][0]>0 for c in controls.values()))
    return dict(beta=COHORTS[tag],models=info,vs=vs,common_vs=common_vs,controls=controls,
                checks=checks,passed=all(checks.values()),rmse=errors(d,tag,COHORTS[tag]))


def report(d):
    cohorts = {tag:summarize(d,tag) for tag in COHORTS}
    ranks = {k:[d[f'{k}{i}_train_rank'].item() for i in range(5)] for k in ('residual','jepa')}
    return dict(seeds=[d[f'seed{i}'].item() for i in range(5)],scalar_beta=d['beta'].item(),
                train_errors=errors(d,'train',.8),train_effective_rank=ranks,
                replication=replication(d),cohorts=cohorts,
                advance=all(cohorts[t]['passed'] for t in ('exterior','strong')))


if __name__=='__main__':
    if len(sys.argv)==3:
        pack(Path(sys.argv[1]),sys.argv[2])
    with np.load(sys.argv[-1]) as archive:
        results = report(archive)
    print(json.dumps(results,default=lambda v:v.item(),indent=2,allow_nan=False))
