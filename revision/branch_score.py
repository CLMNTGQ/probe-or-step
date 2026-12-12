"""Exploratory paired utilities of jointly observed interventions."""
from pathlib import Path
import numpy as np
import sys
import json
from branch_data import rng,PRICE,OPTIONS

MODELS = ['constant','ridge','bayes','direct','direct_aux','rollout','jepa']


def pack(work,dest):
    archive = {}
    for task in ('walk','push'):
        rows = [np.load(Path(work)/f'{task}{i}.npz') for i in range(5)]
        for k in rows[0].files:
            archive[task+'_'+k] = np.stack([r[k] for r in rows])
    with open(dest,'xb') as f:
        np.savez_compressed(f,**archive)


def summary(task,file):
    d = {k.split('_',1)[1]:file[k] for k in file.files if k.startswith(task+'_')}
    labels = d['labels'].astype(float)
    pay = labels-np.array([*PRICE,.05])
    f,n,m,_ = pay.shape
    with np.load('revision/feedback.npz') as prev:
        assert np.array_equal(d['action'],prev[task+'_first'])
        assert np.array_equal(d['plans'][...,0],prev[task+'_keep'])
        grid = prev['push_grid'] if task=='push' else None
    with np.load('revision/consequence_metrics.npz') as prev:
        assert np.array_equal(labels[...,0],prev[task+'_jepa'][...,-1])
    val = {k:pay[...,j] for j,k in enumerate(OPTIONS)}
    val['oracle'] = pay[...,:3].max(-1)
    if grid is not None:
        from feedback_data import load
        truth = load('push')[-1]
        _,a,b = np.indices(grid.shape)
        val['grid'] = truth[a,b,d['action'],grid].astype(float)
    chosen = {}
    for k in MODELS:
        assert np.isfinite(d[k]).all() and d[k].min()>=0 and d[k].max()<=1+1e-14  # softmax roundoff
        chosen[k] = (d[k]-PRICE).argmax(-1)
        val[k] = np.take_along_axis(pay,chosen[k][...,None],-1)[...,0]
        assert (val[k]<=val['oracle']).all()
    j = chosen['jepa']
    val['masked'] = np.where(j==2,val['blind'],val['jepa'])
    val['no_probe'] = np.where(d['jepa'][...,0]>=d['jepa'][...,1],val['keep'],val['correct'])
    gen = rng(197+int(task=='push'))
    starts = gen.multinomial(n,np.full(n,1/n),size=5000)/n
    fits = gen.multinomial(f,np.full(f,1/f),size=5000)/f

    def analyze(sl):
        def interval(delta):
            a = 100*delta[:,:,sl].mean(2)
            boot = ((starts@a.T)*fits).sum(1)
            return [a.mean(),*np.quantile(boot,[.025,.975])]
        means = {k:v[:,:,sl].mean() for k,v in val.items()}
        effects = {k:interval(val['jepa']-v) for k,v in val.items() if k!='jepa'}
        sensor = val['probe']-val['blind']
        selected = (j[:,:,sl]==2)
        realized = sensor[:,:,sl][selected]
        gain = val['blind']-val['correct']
        assert np.allclose(sensor+gain,val['probe']-val['correct'])
        metrics = {}
        for k in MODELS:
            decisions = chosen[k][:,:,sl]
            y = labels[:,:,sl,:3]
            pred = d[k][:,:,sl]
            e = pred-y
            metrics[k] = dict(frequencies=[(decisions==a).mean() for a in range(3)],
                              raw_success=means[k]+.05*(decisions==2).mean(),
                              brier=(e**2).mean(),pair_mse=((e-np.roll(e,1,axis=-1))**2).mean(),
                              by_fit=val[k][:,:,sl].mean((1,2)).tolist())
        return dict(net=means,by_setting={k:v[:,:,sl].mean((0,1)).tolist() for k,v in val.items()},
                    metrics=metrics,versus=effects,sensor=interval(sensor),
                    blind_minus_correct=interval(gain),probe_minus_correct=interval(val['probe']-val['correct']),
                    motion_before_price=interval(gain+.05),
                    feasible=d['feasible'][:,:,sl].mean((0,1,2)).tolist(),
                    sensor_rescued=int((sensor[:,:,sl]>.5).sum()),sensor_spoiled=int((sensor[:,:,sl]<-.5).sum()),
                    selected_sensor=dict(count=int(selected.sum()),total=selected.size,
                        rescued=int((realized>.5).sum()),spoiled=int((realized<-.5).sum()),
                        conditional_points=100*realized.mean() if len(realized) else None))
    result = dict(starts=n,seed=d['seed'].tolist(),fit_raw=d['fit_rates'].mean(0).tolist(),
                  diagnostics={k:d[k+'_diag'].mean(0).tolist() for k in MODELS if k+'_diag' in d},
                  familiar=analyze(slice(None,m//2)),shift=analyze(slice(m//2,None)))
    effects = result['shift']['versus']
    result['margin_pass'] = all(effects[k][0]>=1 and effects[k][1]>0 for k in
                                 OPTIONS+['constant','ridge','bayes','direct','direct_aux','rollout'])
    result['information_pass'] = effects['masked'][1]>0
    return result


if __name__=='__main__':
    if len(sys.argv)==3:
        pack(sys.argv[1],sys.argv[2])
    with np.load(sys.argv[-1]) as archive:
        results = {task:summary(task,archive) for task in ('walk','push')}
    print(json.dumps(results,default=lambda v:v.item(),indent=2,allow_nan=False))
