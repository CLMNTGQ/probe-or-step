"""Recompute early decision contrasts from recorded rows, before any rounding."""
from collections import Counter
import json, runpy
from pathlib import Path
import numpy as np
from scipy.special import softmax
from scipy.stats import multivariate_normal
from itertools import product

lib=runpy.run_path('revision/replay.py')
read,ci,extract,close = [lib[k] for k in ('read','ci','extract','close')]
out={}
def select(rows, **filters):
    return [r for r in rows if all(r[k]==str(v) for k,v in filters.items())]
def total(rows,k='success'):
    return sum(int(r[k]) for r in rows)
def vec(rows,k='success'):
    return np.array([float(r[k]) for r in sorted(rows,key=lambda x:(x['seed'],x.get('support',''),x.get('ticks','')))])
def early():
    exact=runpy.run_path('experiments/exact_probe.py')['branch_value']
    out['analytic']=[exact(.85,.85,0)-exact(q,1,0) for q in (.55,.65,.75)]+[exact(.65,1,.5),exact(.85,.85,.5),exact(.85,.85,0)-exact(.5,.85,0)]
    close(exact(.85,.85,29/89),exact(.65,1,29/89))
    path=Path('experiments/microduck')
    tree=lib['ast'].parse((path/'bayes.py').read_text())
    tree.body=[x for x in tree.body if isinstance(x,(lib['ast'].FunctionDef,lib['ast'].ClassDef))]
    design=json.loads((path/'design.json').read_text())
    env=dict(lib,DESIGN=design,BRANCHES=('direct','probe'),SUPPORTS=('firm','soft'),
             multivariate_normal=multivariate_normal,softmax=softmax,product=product,Path=Path)
    exec(compile(tree,'bayes.py','exec'),env)
    grid=env['read_runs'](Path('research/microduck-sim/rollouts.jsonl.gz'))
    records,diag=env['evaluate'](grid)
    assert diag==read('microduck-sim/diagnostics.json')
    for row,saved in zip(records,read('microduck-sim/scores.csv'),strict=True):
        for k,v in row.items():
            if isinstance(v,str): assert saved[k]==v
            else: close(float(saved[k]),v)
    hold=env['per_branch'](grid,range(*design['test_seeds']),'probe')
    out['heatmap']={f"{r['goal']} {r['cm']} {r['degrees']}":100*r['gain'] for r in records}
    out['ceiling']=env['outcome'](hold,design['goals']['turn25'],4,10).any(-1).sum(0).tolist()
    out['microduck']=[diag,next(r for r in records if [r['goal'],r['cm'],r['degrees']]==design['primary']),sum(r['gain']<0 for r in records),sum(r['gain']==0 for r in records)]
    for name in ['world-model-v1/paired-decisions-3','world-model-v1/paired-decisions-5','latent-prediction/paired-decisions-5']:
        data=read(name+'.csv')
        for t in (60,80):
            for m in sorted(set(r['method'] for r in data)):
                rows=select(data,method=m,motion_ticks=t)
                a=[r for r in rows if r['support_ms']!='40']
                assert len(a)==64
                d=vec(a,'probe')-vec(a,'direct')
                out[f'{name} {t} {m}']=[total(a),total(a,'chose_probe'),float((vec(a,'p_probe')-vec(a,'p_direct')).mean()),ci(d.reshape(32,2).mean(1),193),[total(select(rows,support_ms=x)) for x in [20,65,40]],float((vec(select(rows,support_ms=40),'probe')-vec(select(rows,support_ms=40),'direct')).mean()),dict(Counter(r['action_direct'] for r in a))]
    data=read('world-model-v1/paired-decisions-5.csv')
    x,y=[[r for r in select(data,method=m,motion_ticks=60) if r['support_ms']!='40']
         for m in ['rssm_feedback','bayes']]
    assert [(r['seed'],r['support_ms']) for r in x]==[(r['seed'],r['support_ms']) for r in y]
    out['rssm minus bayes']=ci((vec(x)-vec(y)).reshape(32,2).mean(1),193)
    out['soft choices']=[sorted(set(r['action_probe'] for r in select(rows,support_ms=65))) for rows in [x,y]]
    data=read('latent-prediction/decisions.csv')
    for t in (60,80):
        for m in ['latent','observation','latent_particles']:
            a=[r for r in select(data,ticks=t,model=m,condition='clean') if r['support']!='40']
            assert len({(r['seed'],r['support']) for r in a})==64
            assert all(int(r['first'])==int(float(r['score_probe'])>float(r['score_direct'])) for r in a)
            assert len(a)==64 and all(r['success']==r[['direct','probe'][int(r['first'])]] for r in a)
            out[f'{m} {t}']=[total(a),total(a,'first'),total(a,'direct'),total(a,'probe'),
                             *[dict(Counter(r['action_'+k] for r in a)) for k in ('direct','probe')]]
    shared={}
    for path in ('decisions','paired-decisions-5'):
        for r in read('latent-prediction/'+path+'.csv'):
            for branch in ('direct','probe'):
                key=(r['seed'],r.get('support',r.get('support_ms')),r.get('ticks',r.get('motion_ticks')),branch,r['action_'+branch])
                assert shared.setdefault(key,r[branch])==r[branch]
    out['unique selected outcomes']=len(shared)
    out['native']=dict(Counter(r['method'] for r in read('latent-prediction/rssm-terminal.csv') if r['success']=='True' and r['support']=='65'))
    data=read('reader-transfer/decisions.csv')
    for t in (60,80):
        for m in ('latent','observation'):
            sets=[]
            for a,b in product(('observed','predicted'),repeat=2):
                rows=select(data,ticks=t,encoder=m,fit_pre=a,fit_post=b)
                sets.append(vec([r for r in rows if r['support']!='40']))
            out[f'reader {m} {t}']=[[int(x.sum()) for x in sets],ci((sets[-1]-sets[0]).reshape(32,2).mean(1),42),total(select(rows,support=40))]
    matrix=select(read('geometry-probe/oracle-matrix.csv'),ticks=80)
    cases=select(data,encoder='latent',fit_pre='predicted',fit_post='predicted',support=40,ticks=80)
    assert len(cases)==32 and total(cases)==0
    out['oracle']=sum(any(int(a['ok']) for a in select(matrix,seed=r['seed'],branch=r['first'])) for r in cases)
    assert out['oracle']==total(select(read('geometry-probe/oracle-ceilings.csv'),ticks=80),'selected_branch_ceiling')
    data=read('geometry-probe/decisions.csv')
    rng=np.random.default_rng(971)
    for goal in ['primary','transfer']:
        a=select(data,goal=goal,model='latent',adaptive=1)
        b=select(data,goal=goal,model='latent',adaptive=0)
        out[goal]=[total(a),total(b),int(sum(vec(a,'first')!=vec(b,'first')))]
        for model in ('direct','bayesian','fork_only'):
            v=select(data,goal=goal,model=model,adaptive=1)
            diff=(vec(a)-vec(v)).reshape(32,8).mean(1)
            out[goal+model]=[total(v),float(diff.mean()),*np.quantile(rng.choice(diff,(5000,32)).mean(1),[.025,.975]).tolist()]
        for t in (60,80):
            x,y=[select(z,ticks=t) for z in (a,b)]
            d,e=[vec(z,'probe')-vec(z,'direct') for z in (x,y)]
            out[goal+str(t)]=[float(d.mean()),float((vec(x,'p_probe')-vec(x,'p_direct')).mean()),float(e.mean()),ci((d-e).reshape(32,4).mean(1),763)]
    data=read('prior-intervention/decisions.csv.gz')
    out['preview']=sum((float(r['p_soft'])>.5)==(r['support']=='65') for r in read('prior-intervention/preview.csv'))
    for t,m,c in product([60,80],['geometry','bayes'],['masked','matched']):
        rows=select(data,ticks=t,model=m,channel=c)
        groups=[select(rows,anticipate=i,feedback=j) for i,j in product((0,1),repeat=2)]
        out[f'prior {t} {m} {c}']=[[total(v,k) for k in ('first','direct','pivot','success')] for v in groups]
    out['upper']=1-.05**(1/64)
    data=read('weight-shift/test-decisions.csv')
    for m,c in product(['latent','raw'],['masked','matched']):
        a,b=[select(data,channel=c,model=m,anticipate=i) for i in [1,0]]
        d=vec(a)-vec(b)
        out[m+c]=[total(a),total(b),sum(x['first']!=y['first'] for x,y in zip(a,b)),ci(d.reshape(64,2).mean(1),1941),[int((d==i).sum()) for i in (1,-1,0)],
                 [total(a,k) for k in ('pivot','pivot_blind','lateral','lateral_blind')], [float(vec(a,k).mean()) for k in ('pivot_score','lateral_score')]]
    data=read('weight-shift/test-mechanics.csv')
    for g in sorted(set(r['gesture'] for r in data)):
        a=select(data,gesture=g)
        out['mechanics '+g]=[float(np.mean([float(r[k]) for r in a])) for k in ('rms_share_change','travel_cm')]
    data=read('roll-probe/decisions.csv')
    for g in sorted(set(r['gesture'] for r in data)):
        for s in [20,65]:
            rows=select(data,gesture=g,support=s)
            out[g+str(s)]=[total(rows,'fixed'),total(rows,'sensor'),len(select(rows,inferred_support=s))]
if __name__=='__main__':
    early()
    print(json.dumps(out,indent=2,default=lambda v:v.item()))
