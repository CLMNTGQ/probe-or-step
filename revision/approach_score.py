"""Exploratory A1/A2 gates and a physical-state proxy for the B pipeline."""
import gzip
import json
from itertools import product

import numpy as np
from pilot import w, gates, summary, pilot, power, rng, decode, likelihood, switches

SPEEDS = ['0.2','0.23','0.26']


def read():
    with gzip.open('revision/approach.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    g = {(r['seed'],r['branch'],r['support'],r['action']):r for r in rows}
    keys = list(product(range(2026121300,2026121364), SPEEDS, w.SUPPORTS, range(16)))
    assert len(rows)==len(g)==len(keys) and set(g)==set(keys)
    def field(name):
        a = np.array([g[k][name] for k in keys])
        assert np.isfinite(a).all()
        return a.reshape(64,3,2,16,*a.shape[1:])
    feat, end = field('feature'), field('endpoint')
    for a in [feat,end]:
        assert np.all(a==a[:,:,:,:1])
    x = np.log(feat[:,:,:,0].clip(1e-8))
    dwell = field('dwell')
    y = w.outcome((x,dwell,field('fallen')),w.DESIGN['goals']['turn25'],1,10)
    return x,y,end[:,:,:,0],dwell.mean(-2)


def paired(x,y,lost,stream):
    z = decode(x[:32],x)
    law = likelihood(z[:32],lost)
    train = y[:32].mean(0)
    i,s = np.indices((32,2))
    vals = []
    for b in range(2):
        a = (law[b].T @ train[b]).argmax(1)
        vals.append((1-lost[b])*y[32+i,b,s,a[z[32:,b]]] + lost[b]*y[32+i,b,s,a[2]])
    delta = (vals[1]-vals[0]).mean(1)
    draws = rng(stream).choice(delta,(10000,32)).mean(1)
    return dict(gross=delta.mean(), paired_interval=np.quantile(draws,[.025,.975]).tolist())


def proxy(x,y,pose):
    # All candidates share the fitted decoder, inference rule and the continuation reader.
    lost = np.array([.6,.1])
    z = decode(x[:16],x)
    law = likelihood(z[:16],lost)
    reader = y[:16].mean(0)
    scale = pose[:16].std(axis=(0,1,2,3)).clip(1e-8)
    def contexts(start,n,stream):
        gen = rng(stream)
        u = gen.uniform(.1,.9,n)
        prior = np.column_stack([1-u,u])
        s = (gen.random(n)<u).astype(int)
        cost = gen.uniform(0,.4,n)
        idx = np.arange(start,start+n)
        keep, erase, actions = [], [], []
        for b in range(2):
            packets = np.where(gen.random(n)<lost[b],2,z[idx,b,s])
            weights = prior[:,:,None]*law[b]
            blind = (prior @ reader[b]).argmax(1)
            live = (weights.transpose(0,2,1) @ reader[b]).argmax(2)
            keep.append(y[idx,b,s,live[np.arange(n),packets]].astype(float))
            erase.append(y[idx,b,s,blind].astype(float))
            actions.append((weights,live,blind))
        return prior,cost,np.array(keep),np.array(erase),actions
    sel,ev = contexts(16,16,40),contexts(32,32,41)
    def forecast(model,ctx):
        prior,cost,keep,erase,actions = ctx
        full,blind = [], []
        for b,(weights,live,base) in enumerate(actions):
            full.append((weights*model[b][:,live].transpose(1,0,2)).sum((1,2)))
            blind.append((prior*model[b][:,base].T).sum(1))
        return np.array(full),np.array(blind)
    def reward(model):
        f,_ = forecast(model,ev)
        return np.where(f[1]-ev[1]>f[0],ev[2][1]-ev[1],ev[2][0])
    pools = []
    gen = rng(42)
    for k in range(8):
        models, metrics = [], []
        for _ in range(8):
            idx = gen.integers(16,size=16)
            m = y[idx].mean(0)
            models.append(m)
            residual = pose[16:32]-pose[idx].mean(0)
            track = np.sqrt((residual[:,0,...,:2]**2).sum(-1).mean())
            f,b = forecast(m,sel)
            value_error = ((f-b-(sel[2]-sel[3]))**2).mean()
            metrics.append([track,value_error,((residual/scale)**2).mean()])
        scores = np.array(metrics)
        best = scores[:,0].min()
        eligible = np.flatnonzero(scores[:,0]<=best+max(.0001,.05*best))
        row = dict(scores=metrics,eligible=eligible.tolist())
        if len(eligible)>=2:
            a,b = [int(eligible[scores[eligible,j].argmin()]) for j in (1,2)]
            ra,rb = reward(models[a]),reward(models[b])
            row.update(winners=[a,b],returns=[ra.mean(),rb.mean()],delta=(ra-rb).mean())
        pools.append(row)
    return dict(columns=['position_rmse_m','value_change_mse','standardized_pose_mse'],
                pools=pools,reference_return=reward(reader).mean(),
                mean_delta=np.mean([r['delta'] for r in pools]) if all('delta' in r for r in pools) else None)


def controls():
    m = np.stack([np.eye(2)]*2)
    zero = np.array([[0,0,1],[0,0,1]])
    perfect = np.array([[1,0,0],[0,1,0]])
    prior = np.array([.5,.5])
    cost = np.array([.01,.60])
    assert switches(m,np.stack([zero,zero]),prior,cost).tolist()==[0,0]
    assert switches(m,np.stack([zero,perfect]),prior,cost).tolist()==[2,0]


if __name__ == '__main__':
    controls()
    x,y,end,pose = read()
    oracle = summary(y[:32].mean(0))[1]
    alt = min((1,2),key=lambda j:abs(oracle[j]-oracle[0]))
    gap = np.linalg.norm(end[32:,0]-end[32:,alt],axis=-1).mean()
    result = dict(design_oracle=oracle.tolist(),alternative=SPEEDS[alt],separation_m=gap,
                  validation_oracle_by_support=y[32:,[0,alt]].mean(0).max(-1).tolist())
    for i,(name,indices,loss) in enumerate([
            ('A1_received',[0,0],[1,0]),('A1_intermittent',[0,0],[1,.1]),
            ('A2_native',[0,alt],[0,0]),('A2_intermittent',[0,alt],[.6,.1])]):
        xx,yy,lost = x[:,indices],y[:,indices],np.array(loss)
        r = result[name] = gates(xx,yy,32,lost)
        r.update(paired(xx,yy,lost,44+i))
        assert np.isclose(r['gross']-.01,r['net'][0])
        if i<2:
            r['branches'][0].pop('raw')
        d,c = pilot(xx,yy,32,lost,30+i)
        r['precision'] = power(d,c,34+i)
    result['B_proxy'] = proxy(x[:,[0,alt]],y[:,[0,alt]],pose[:,[0,alt]])
    print(json.dumps(result,indent=2,allow_nan=False))
