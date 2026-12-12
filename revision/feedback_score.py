"""Paired scoring. Command and suffix IDs use the archived lexicographic order."""
from pathlib import Path
import sys
import json
import numpy as np
from feedback_data import load,rng
from feedback_references import references


def pack(folder,dest):
    archive = {}
    for task in ('walk','push'):
        rows = [np.load(Path(folder)/f'{task}{i}.npz') for i in range(5)]
        choices = {k:np.stack([r[k] for r in rows]) for k in rows[0].files}
        choices.update(references(task,choices['first'],load(task)))
        archive.update({task+'_'+k:v for k,v in choices.items()})
    with open(dest,'xb') as f:
        np.savez_compressed(f,**archive)


def observations(task,archive):
    d = {k.split('_',1)[1]:archive[k] for k in archive.files if k.startswith(task+'_')}
    first = d.pop('first')
    surprise = d.pop('surprise')
    seeds = d.pop('seed')
    truth = load(task)[-1]
    n,m,size,tails = truth.shape
    assert first.shape==(5,n,m) and first.max()<size and np.isfinite(surprise).all()
    assert np.array_equal(d['zero'],d['keep'])
    _,r,c = np.indices(first.shape)
    ok = truth[r,c,first]
    possible = ok.any(-1)
    outcome = {}
    lost = {}
    for k,j in d.items():
        assert j.shape==first.shape and j.max()<tails
        outcome[k] = np.take_along_axis(ok,j[...,None],-1)[...,0]
        prefix = ok.reshape(5,n,m,size,size).any(-1)
        lost[k] = ~np.take_along_axis(prefix,(j//size)[...,None],-1)[...,0]
        assert not (outcome[k]&(~possible|lost[k])).any()
    with np.load('revision/consequence_metrics.npz') as prev:
        assert np.array_equal(outcome['keep'],prev[task+'_jepa'][...,-1])
        assert np.array_equal(~possible,prev[task+'_jepa'][...,3])
        assert np.array_equal(lost['keep'],prev[task+'_jepa'][...,4])
    return first,seeds,surprise,d,possible,outcome,lost


def study(task,archive):
    first,seeds,surprise,actions,possible,outcome,lost = observations(task,archive)
    f,n,m = first.shape
    gen = rng(185+int(task=='push'))
    starts = gen.multinomial(n,np.full(n,1/n),size=5000)/n
    fits = gen.multinomial(f,np.full(f,1/f),size=5000)/f
    result = dict(starts=n,seed=seeds.tolist())
    with open('revision/consequences.json') as file:
        result['settings'] = json.load(file)[task]['settings']
    def block(sl):
        base = outcome['keep'][:,:,sl]
        def contrast(a,b):
            delta = 100*(outcome[a][:,:,sl].astype(float)-outcome[b][:,:,sl]).mean(2)
            boot = ((starts@delta.T)*fits).sum(1)
            return [delta.mean(),*np.quantile(boot,[.025,.975])]
        means = {}
        for name,all_hits in outcome.items():
            hits = all_hits[:,:,sl]
            means[name] = dict(success=hits.mean(),rescued=(hits&~base).mean(),
                               spoiled=(~hits&base).mean(),lost2=lost[name][:,:,sl].mean(),
                               changed=(actions[name][:,:,sl]!=actions['keep'][:,:,sl]).mean(),
                               by_fit=hits.mean((1,2)).tolist(),by_setting=hits.mean((0,1)).tolist())
        comparisons = {k:contrast('error',k) for k in outcome if k not in ('error','zero')}
        standalone = {k:contrast(k,k+'0') for k in ('ridge','filter','grid') if k in outcome}
        return dict(oracle=possible[:,:,sl].mean(),oracle_by_setting=possible[:,:,sl].mean((0,1)).tolist(),
                    mismatch_mean=surprise[:,:,sl].mean(),means=means,error_minus=comparisons,
                    response_gain=standalone)
    result['familiar'] = block(slice(None,m//2))
    result['shift'] = block(slice(m//2,None))
    d = result['shift']['error_minus']
    result['feedback_pass'] = d['keep'][0]>=1 and all(d[k][1]>0 for k in ('keep','state','mismatch'))
    result['specific_pass'] = result['feedback_pass'] and all(d[k][1]>0 for k in ('obs','gru','filter','grid') if k in d)
    return result


if __name__=='__main__':
    if len(sys.argv)==3:
        pack(sys.argv[1],sys.argv[2])
    with np.load(sys.argv[-1]) as archive:
        results = {task:study(task,archive) for task in ('walk','push')}
    print(json.dumps(results,default=lambda v:v.item(),indent=2,allow_nan=False))
