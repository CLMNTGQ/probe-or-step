"""Exploratory load-order benchmark. Run from repository root."""
import json
import numpy as np
from sklearn.tree import DecisionTreeRegressor
from pilot import p, rng
from memory_load import pulse
from recovery_score import groups, ORDER, PRICE
from prefix_score import solve


def inputs(task):
    if task == 'walk':
        with np.load('revision/memory.npz') as data:
            assert np.array_equal(data['seeds'], np.arange(2026122100, 2026122164))
            x, mid, e = (data[key] for key in ('trace','mid','errors'))
        assert x.shape == (64,2,2,25,4) and e.shape == (64,2,2,64,3)
        assert np.isfinite(e).all()
        def rms(k):
            return np.log(np.sqrt((x[...,:k,:]**2).mean(-2)).clip(1e-8))
        ok = (e[...,0]<=.01)&(e[...,1]<=np.deg2rad(10))&(e[...,2]>=.5)
        gates = [(None,None)]+[(i/100,t) for i in range(13) for t in [.01,.02]]
        yield '0.065',32,rms(5),rms(25),mid,ok,gates,.15
    else:
        noise = rng(142).normal(size=(1024,2,3))*p.SIGMA
        gates = [(None,None)]+[(i/100,t) for i in range(-10,41) for t in [.025,.05]]
        for m in (.8,1.12):
            packet, mid, end = map(np.stack,zip(pulse(m,0),pulse(m,1)))
            x = packet[None]+noise[:,None]
            ok = abs(end-.13)<=p.RADIUS
            yield str(m),512,x[...,1:2],x,np.broadcast_to(mid,(1024,2,2,7)),np.broadcast_to(ok,(1024,2,2,343)),gates,.13


def fit(y, f, z, rights):
    # Axes are reset, history, support, sequence. Only design rows enter.
    plans, gains, filters = [], [], []
    for h in range(3):  # h=2 removes the fixture record
        ps, gs, bs = [], [], []
        subset = np.ones_like(f,bool)
        if h<2:
            subset[:,1-h] = False
        for bit in (0,1):
            mask = subset & (f==bit)
            if not mask.any():
                mask = subset
            joint = np.stack([y[mask & (z==b)].sum(0) for b in (0,1)])
            pol, v = solve(joint,rights)
            ps.append(pol)
            gs.append((v[4]-v[ORDER])/mask.sum())
            if h<2:
                # The propagated load trajectory is deterministic given history
                # and commands. Marginalize over support, using its design bank.
                posterior = mask.sum((0,1))/mask.sum()
                prob = z[:,h].mean(0)
                law = np.stack([1-prob,prob])
                independent = (law*posterior)@y[:,h].mean(0)
                _, w = solve(independent,rights)
                bs.append(w[4]-w[ORDER])
        plans.append(ps)
        gains.append(gs)
        if h<2:
            filters.append(bs)
    return np.array(plans),np.array(gains),np.array(filters)


def features(c,h,q):
    return [[c['dist'],c['center'],c['tol'],h,q,t//4+1,t%2,(t%4)//2] for t in range(8)]


def rules(cal, f, stream):
    X,Y,W = [],[],[]
    thresholds = np.empty((2,2,8,2))
    d = np.array([c['dist'] for c in cal if c['id']])
    grid = np.array([(s,t) for s in (-1,1) for t in [-1,*np.unique(d),np.inf]])
    choose = grid[:,0,None]*d <= np.prod(grid,axis=1)[:,None]
    for h in range(2):
        for q in range(2):
            for c in cal:
                X.extend(features(c,h,q))
                Y.extend(c['gain'][h,q])
                W.extend([(f[:,h]==q).sum()]*8)
            g = np.stack([c['gain'][h,q] for c in cal if c['id']])-PRICE
            thresholds[h,q] = grid[(choose@g).argmax(0)]
    tree = DecisionTreeRegressor(max_depth=4,min_samples_leaf=8,
            random_state=int(rng(stream).integers(2**31))).fit(X,Y,sample_weight=W)
    return thresholds,tree


def condition(data,k,j):
    name,n,fast,full,mid,ok,gates,goal = data
    size = mid.shape[-1]
    rights = groups(size)
    def decode(x):
        assert np.isfinite(x).all()
        train = x[:n]
        dist = (x[...,None,:]-train.mean((0,1)))/train.std((0,1,2)).clip(1e-10)
        return (dist**2).sum(-1).argmin(-1)
    f,z = decode(fast),decode(full)
    assert np.isfinite(mid).all() and f.shape==z.shape==(2*n,2,2)
    cal,reserve = [],[]
    for num,(center,tol) in enumerate(gates):
        allowed = np.ones_like(mid,bool) if not num else abs(mid-center)<=tol
        y = ok & allowed.repeat(size**2,axis=-1)
        rates = y[:n].mean(0)
        if not (rates.max(-1)>=.2).all():
            continue
        pol,g,b = fit(y[:n],f[:n],z[:n],rights)
        c = dict(id=num,dist=abs(goal-center) if num else -1.,center=center or 0,
                 tol=tol or 0,pol=pol,gain=g,bayes=b,oracle=rates.argmax(-1),
                 constant=rates.mean(1).argmax(-1),
                 disjoint=bool(((rates==rates.max(-1,keepdims=True)).all(1).sum(-1)==0).all()))
        if num and ((num-1)//2)%2==1-k:
            c['valid'] = y[n:]
            reserve.append(c)
        else:
            cal.append(c)
    report = dict(condition=name,calibration=[c['id'] for c in cal],
                  reserved=[c['id'] for c in reserve],
                  free=float((f[n:]==np.arange(2)).mean()),paid=float((z[n:]==np.arange(2)).mean()),
                  terminal_flip=float((ok[:,0]!=ok[:,1]).mean()),
                  validation_flip=float((ok[n:,0]!=ok[n:,1]).mean()))
    if not reserve or not any(c['id'] for c in cal):
        return report,None
    thresholds,tree = rules(cal,f[:n],143+j+k)
    i,h,s = np.indices(f[n:].shape)
    q,r = f[n:],z[n:]
    values,details = [],[]
    for c in reserve:
        y = c['valid']
        direct = np.array([[tree.predict(features(c,a,b)) for b in range(2)] for a in range(2)])
        t = thresholds[h,q]
        result = {}
        for label,hist in [('pooled',2),('planner',h)]:
            def score(choice):
                seq = c['pol'][hist,q,choice,r]
                return y[i,h,s,seq].astype(float)
            early = score(4)
            late = np.stack([score(a) for a in ORDER],-1)
            def value(buy):
                return np.where(buy,early[...,None]-PRICE,late).mean((1,2,3))
            buy = c['gain'][hist,q]>PRICE
            result[label] = value(buy)
        result.update(wait=value(False),always=value(True),filter=value(c['bayes'][h,q]>PRICE),
                      distance=value(t[...,0]*c['dist']<=t[...,0]*t[...,1]),
                      direct=value(direct[h,q]>PRICE),early_success=early.mean((1,2)),
                      blind=score(0).mean((1,2)),constant=y[i,h,s,c['constant'][h]].mean((1,2)),
                      oracle=y[i,h,s,c['oracle'][h,s]].mean((1,2)),buy=buy.mean((1,2,3)),
                      schedule_switch=(buy.any(-1)!=buy.all(-1)).mean((1,2)),
                      order_switch=(buy[:,0]!=buy[:,1]).mean((1,2)),
                      net_upper=np.maximum(early[...,None]-PRICE,late).mean((1,2,3)))
        same = q[:,0]==q[:,1]
        details.append(dict(id=c['id'],viable=bool((y.mean(0).max(-1)>=.2).all()),
                            disjoint_design=c['disjoint'],same_free_pairs=int(same.sum()),
                            switched_same_free=int((buy[:,0]!=buy[:,1])[same].sum()),
                            means={a:b.mean() for a,b in result.items()}))
        values.append(result)
    report['cases'] = details
    return report,{key:np.mean([v[key] for v in values],0) for key in values[0]}


def summarize(task,j):
    reports,values = zip(*(condition(data,k,j) for k,data in enumerate(inputs(task))))
    result = dict(conditions=reports,advance=False)
    if any(v is None for v in values):
        result['issue'] = 'Insufficient viable combinations'
        return result
    a = {key:np.mean([v[key] for v in values],0) for key in values[0]}
    n = len(a['planner'])
    weights = rng(146+j).multinomial(n,np.full(n,1/n),size=5000)/n
    result['means'] = {key:v.mean() for key,v in a.items()}
    def summary(d):
        return dict(points=100*d.mean(),interval=np.quantile(weights@(100*d),[.025,.975]).tolist())
    result['vs'] = vs = {key:summary(a['planner']-a[key]) for key in
                          ('wait','always','filter','distance','pooled','direct')}
    result['oracle_over_constant'] = summary(a['oracle']-a['constant'])
    result['oracle_over_free'] = summary(a['oracle']-a['blind'])
    result['checks'] = checks = dict(
        margin=all(vs[k]['points']>=1 and vs[k]['interval'][0]>0 for k in ('wait','always','filter','distance')),
        direct=vs['direct']['points']>0,history=vs['pooled']['points']>0,
        decoding=all(c['free']<.75 for c in reports),
        disjoint=all(c['disjoint_design'] for group in reports for c in group['cases']),
        oracle=result['oracle_over_constant']['points']>=10,
        interior=.2<=a['constant'].mean()<=.8)
    result['advance'] = all(checks.values())
    return result


if __name__=='__main__':
    print(json.dumps({t:summarize(t,j) for j,t in enumerate(('walk','push'))},
                     default=lambda v:v.item(),indent=2,allow_nan=False))
