"""Summarize paired results and keep one record per fit, setting and start."""
import json
from pathlib import Path
import sys
import numpy as np
from consequence_data import METRICS, baselines, metrics, walk, push, rng, p

NEURAL = ['direct','direct_aux','recurrent','jepa']
DIAG = ['parameters','mean_encoder_sd','effective_rank','action_change']


def pack(folder,dest):
    archive = {}
    for task in ('walk','push'):
        bank = walk() if task=='walk' else push()
        x,y,_,v,truth = bank
        for key,pred in baselines(task,x,y,v).items():
            archive[task+'_'+key] = metrics(pred,truth)[None]
        rows = [np.load(Path(folder)/f'{task}{i}.npz') for i in range(5)]
        for key in ['seed',*NEURAL,*[m+'_diag' for m in NEURAL]]:
            archive[task+'_'+key] = np.stack([r[key] for r in rows])
        assert all(r['seed']==rng(162+i).integers(2**31) for i,r in enumerate(rows))
        archive[task+'_attainable'] = truth[-1].any(-1)
        archive[task+'_rates'] = np.stack([t.mean(-1) for t in truth],-1)
    with open(dest,'xb') as f:
        np.savez_compressed(f,**archive)


def summarize(archive,task):
    settings = ['0.020','0.065','0.035','0.080'] if task=='walk' else [
        f'{m:.2f} kg / {mu:.2f}' for m,mu in np.vstack([p.MODES,p.UNSEEN])]
    methods = ['constant','filter','ridge',*NEURAL]
    if task=='walk':
        methods.extend(['last','rms'])
    a = {m:archive[task+'_'+m] for m in methods}
    n = a['jepa'].shape[1]
    result = dict(settings=settings,n=n,training_seeds=archive[task+'_seed'].tolist())
    result['diagnostics'] = {m:dict(zip(DIAG,archive[task+'_'+m+'_diag'].mean(0))) for m in NEURAL}
    result['attainable'] = archive[task+'_attainable'].mean(0).tolist()
    result['prefix_rates'] = archive[task+'_rates'].mean(0).tolist()
    result['by_setting'] = {m:v.mean((0,1)).tolist() for m,v in a.items()}
    gen = rng(167+int(task=='push'))
    draws = gen.multinomial(n,np.full(n,1/n),size=5000)/n
    fits = gen.multinomial(5,np.full(5,.2),size=5000)/5
    def paired(d):
        out = {}
        for j,k in enumerate(METRICS):
            b = ((draws@d[:,:,j].T)*fits).sum(1)
            out[k] = [d[:,:,j].mean(),*np.quantile(b,[.025,.975])]
        return out
    half = len(settings)//2
    for name,ids in [('familiar',slice(None,half)),('shift',slice(half,None))]:
        vals = {m:v[:,:,ids].mean(2) for m,v in a.items()}
        result[name] = dict(means={m:dict(zip(METRICS,v.mean((0,1)))) for m,v in vals.items()},
                            by_fit={m:vals[m].mean(1).tolist() for m in NEURAL},
                            differences={m:paired(vals['jepa']-v) for m,v in vals.items() if m!='jepa'})
    diff = result['shift']['differences']
    result['checks'] = {
        'risk':all(diff[m][k][2]<0 for m in ('filter','direct') for k in ('brier2','brier3')),
        'ablation':diff['recurrent']['brier3'][0]<0,
        'success':all(diff[m]['success'][0]>=.01 for m in ('filter','direct'))}
    result['advance'] = all(result['checks'].values())
    return result


if __name__=='__main__':
    if len(sys.argv)==3:
        pack(sys.argv[1],sys.argv[2])
    with np.load(sys.argv[-1]) as archive:
        results = {task:summarize(archive,task) for task in ('walk','push')}
    print(json.dumps(dict(metrics=METRICS,**results),indent=2,allow_nan=False,default=lambda v:v.item()))
