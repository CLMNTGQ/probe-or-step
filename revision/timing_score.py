"""Empirical two-decision reference. Use only development trajectories."""
import gzip
from itertools import product
import json
import numpy as np
from pilot import p, rng, w

PRICE = .05


def walk():
    ids = list(product(range(2026121800,2026121864),w.SUPPORTS,range(6),range(6)))
    with gzip.open('revision/timing.jsonl.gz','rt') as f:
        rows = list(map(json.loads,f))
    g = {(r['seed'],r['support'],r['a'],r['b']):r for r in rows}
    assert set(ids)==set(g) and len(rows)==len(ids)
    def field(name):
        a = np.array([g[k][name] for k in ids])
        assert np.isfinite(a).all()
        return a.reshape(64,2,6,6,*a.shape[1:])
    x,mid = field('packet'),field('waypoint')
    assert np.all(x==x[:,:,:1,:1]) and np.all(mid==mid[:,:,:,:1])
    y = w.outcome((None,field('dwell'),field('fallen')),w.DESIGN['goals']['turn25'],1,10)
    gates = [(None,None)]+[(i/100,t) for i in range(13) for t in [.01,.02]]
    return np.log(x[:,:,0,0].clip(1e-8)),mid,y,gates,.15


def push():
    bank = p.generate_bank(p.MODES[:2])
    x = bank[None,:,1,:3]+rng(100).normal(size=(1024,2,3))*p.SIGMA
    mid = bank[:,1,0,None]+bank[:,:7,0]
    end = mid[:,:,None]+bank[:,None,:7,0]
    shape = (1024,2,7,7)
    gates = [(None,None)]+[(i/100,t) for i in range(-10,41) for t in [.025,.05]]
    return x,np.broadcast_to(mid[None,:,:,None],shape),np.broadcast_to(abs(end-.13)<=p.RADIUS,shape),gates,.13


def solve(y,z):
    # Joint P(packet, success) for each possible sequence, with balanced support.
    joint = np.stack([(y*(z==q)[:,:,None,None]).mean((0,1)) for q in range(2)])
    n = y.shape[-1]
    direct = joint.reshape(2,-1).argmax(1)
    first = joint.max(-1).sum(0).argmax()
    later = first*n+joint[:,first,:].argmax(1)
    blind = np.repeat(joint.sum(0).argmax(),2)
    oracle = y.mean(0).reshape(2,-1).argmax(1)
    policies = np.stack([direct,later,blind,oracle])
    assert later[0]//n == later[1]//n and blind[0]==blind[1]
    scores = apply(y,z,policies).mean(0)
    assert scores[0]>=scores[1]-1e-12 and scores[1]>=scores[2]-1e-12
    return policies,scores


def apply(y,z,policies):
    i,s = np.indices(z.shape)
    flat = y.reshape(*z.shape,-1)
    return np.stack([flat[i,s,row[s if j==3 else z]].mean(1)
                     for j,row in enumerate(policies)],axis=1)


def controls():
    state = np.array([[0,1]])
    _,s,a,b = np.indices((1,2,2,2))
    for success,truth in [(a==s,[1,.5,.5,1]),(b==s,[1,1,.5,1])]:
        assert np.allclose(solve(success,state)[1],truth)
        assert np.allclose(solve(success,state*0)[1],[.5,.5,.5,1])


def summarize(data,j):
    x,mid,y,gates,goal = data
    n = len(x)//2
    distance = ((x[:,:,None,:]-x[:n].mean(0))/x[:n].std((0,1)).clip(1e-10))**2
    z = distance.sum(-1).argmin(-1)
    weights = rng(101+j).multinomial(n,np.full(n,1/n),size=5000)/n
    def ci(a):
        return [a.mean(),*np.quantile(weights@a,[.025,.975])]
    out = dict(n=n,decoded=(z[n:]==np.arange(2)).mean(),
               order=['immediate','delayed','never','support_aware'],price=PRICE)
    results,values,selected = [],[],[]
    for k,(center,radius) in enumerate(gates):
        ok = y if center is None else y & (abs(mid-center)<=radius)
        policy,fit = solve(ok[:n],z[:n])
        actual = apply(ok[n:],z[n:],policy)
        _,opti = solve(ok[n:],z[n:])
        g = actual[:,0]-actual[:,1]
        feasible = lambda arr: bool((arr.mean(0).max((1,2))>=.2).all())
        if feasible(ok[:n]):
            selected.append(k)
        results.append(dict(id=k,center=center,radius=radius,design_viable=feasible(ok[:n]),
                validation_viable=feasible(ok[n:]),design=fit.tolist(),
                policies=np.stack(np.divmod(policy,y.shape[-1]),-1).tolist(),
                validation=actual.mean(0).tolist(),optimistic=opti.tolist(),
                immediate_minus_delayed=ci(g),net=ci(g-PRICE),
                delayed_minus_never=ci(actual[:,1]-actual[:,2])))
        values.append(actual)
    out.update(gates=results,design_viable=len(selected),
               both_viable=sum(results[k]['validation_viable'] for k in selected))
    if not selected:
        return out
    fit = np.array([results[k]['design'] for k in selected])
    gain = fit[:,0]-fit[:,1]
    hi,lo = selected[gain.argmax()],selected[gain.argmin()]
    a,b = results[hi],results[lo]
    pair = [values[k][:,0]-values[k][:,1] for k in (hi,lo)]
    out.update(high=hi,low=lo,spread=ci(pair[0]-pair[1]),
               reversal=bool(a['validation_viable'] and b['validation_viable']
                             and a['net'][0]>0>b['net'][0]))
    # Threshold fit only on design, tied thresholds prefer fewer purchases.
    observed = np.array(values)[selected]
    dist = np.array([abs(gates[k][0]-goal) if k else np.nan for k in selected])
    finite = np.isfinite(dist)
    rules = []
    for threshold in [-1,*np.unique(dist[finite]),np.inf]:
        for sign in (-1,1):
            rules.append(np.where(finite,sign*dist<=sign*threshold,gain>PRICE))
    threshold_rule = max(rules,key=lambda r:((r*(gain-PRICE)).sum(),-r.sum()))
    def utility(buy):
        return np.where(buy[:,None],observed[:,:,0]-PRICE,observed[:,:,1]).mean(0)
    buys = {'schedule':gain>PRICE,'global':np.full(len(selected),gain.mean()>PRICE),
            'distance':threshold_rule,'always':np.ones_like(finite),'wait':np.zeros_like(finite)}
    reports = {key:utility(mask) for key,mask in buys.items()}
    out['rules'] = {key:dict(utility=ci(a),schedule_advantage=ci(reports['schedule']-a),
                    buy_ids=np.array(selected)[buys[key]].tolist()) for key,a in reports.items()}
    return out


if __name__=='__main__':
    controls()
    print(json.dumps(dict(walk=summarize(walk(),0),push=summarize(push(),1)),
                     indent=2,allow_nan=False))
