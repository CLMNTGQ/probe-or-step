"""Exploratory paired delivery study. Fit all purchasing rules on design data."""
import json
import numpy as np
from sklearn.tree import DecisionTreeRegressor
from recovery_score import banks,groups,ORDER,PRICE,rng
from prefix_push import packets


def inputs(task):
    if task=='push':
        for k,(name,_,mid,ok,gates,goal) in enumerate(banks(task)):
            x=packets()[k]
            yield name,512,x[...,1:2],x,mid,ok,gates,goal
    else:
        with np.load('revision/prefix.npz') as raw,np.load('revision/recovery.npz') as old:
            mid,e=[np.concatenate([old[key][:48],raw[key]]) for key in ('mid','errors')]
            trace=raw['trace']
            def rms(n):
                return np.sqrt(np.mean(trace[:,:,:n]**2,axis=2))
            assert np.allclose(rms(25),np.concatenate([old['x'][:48],raw['x']]))
            ok=(e[...,0]<=.01)&(e[...,1]<=np.deg2rad(10))&(e[...,2]>=.5)
            gates=next(banks('walk'))[-2]
            for k,tau in enumerate(['0.065','0.050'],1):
                idx=[0,k]
                yield tau,48,np.log(rms(5)[:,idx].clip(1e-8)),np.log(rms(25)[:,idx].clip(1e-8)),mid[:,idx],ok[:,idx],gates,.15


def solve(joint,rights):
    # Optimize expected reward with shared commands outside the editable slots.
    policies=[]
    for group in rights:
        values=joint[:,group]
        best=group[np.arange(len(group)),values.argmax(2)]
        sums=values.max(2).sum(0)
        j=np.lexsort((best[1],best[0],-sums))[0]
        policies.append(best[:,j])
    plans=np.array(policies)
    scores=(joint[0,plans[:,0]]+joint[1,plans[:,1]])/1.
    a,b,c,d,e=scores
    assert a<=min(b,c)+1e-10 and max(b,c)<=d+1e-10 and d<=e+1e-10
    return plans,scores


def condition(data,k,j,shuffle=None):
    name,n,fast,full,mid,ok,gates,goal=data
    size=mid.shape[-1]
    rights=groups(size)
    def decode(x):
        a=x[:n]
        dist=((x[:,:,None,:]-a.mean(0))/a.std((0,1)).clip(1e-10))**2
        return dist.sum(-1).argmin(-1)
    f,z=decode(fast),decode(full)
    gen=rng(121+2*j+k) if shuffle is None else shuffle
    shuffled=np.vstack([gen.permutation(a.ravel()).reshape(a.shape) for a in (f[:n],f[n:])])
    modes=dict(planner=f,null=np.zeros_like(f),permuted=shuffled,preview=z)
    law=np.stack([1-z[:n].mean(0),z[:n].mean(0)],1)
    def accuracy(a):
        return (a[n:]==np.arange(2)).mean()
    diagnostics=dict(free=accuracy(f),paid=accuracy(z),permuted=accuracy(shuffled))
    cases=[]
    for num,(center,tol) in enumerate(gates):
        allowed=np.ones_like(mid,dtype=bool) if not num else abs(mid-center)<=tol
        y=ok & allowed.repeat(size**2,axis=-1)
        if not (y[:n].mean(0).max(1)>=.2).all():
            continue
        test=bool(num and ((num-1)//2)%2==1-k)
        dist=abs(goal-center) if num else -1.
        case=dict(id=num,test=test,dist=dist,ok=y)
        for label,bit in modes.items():
            decisions=[]
            for q in (0,1):
                mask=bit[:n]==q
                if not mask.any():
                    mask=np.ones_like(mask)
                joint=np.stack([y[:n][mask & (z[:n]==r)].sum(0) for r in (0,1)])
                pol,s=solve(joint,rights)
                delta=(s[4]-s[ORDER])/mask.sum()
                posterior=mask.sum(0)/mask.sum()
                independent=(law.T*posterior)@y[:n].mean(0)
                _,v=solve(independent,rights)
                decisions.append((pol,delta,v[4]-v[ORDER]))
            pol,g,bayes=[np.stack(a) for a in zip(*decisions)]
            case[label]=(pol,g,bayes)
        cases.append(case)
    # The direct regression target is mean paired gain in each observed design cell.
    # Weight by cell count, which preserves squared loss for tree splits.
    def features(case,q):
        i=case['id']
        return np.array([[case['dist'],gates[i][0] or 0,gates[i][1] or 0,q,
                          t//4+1,t%2,(t%4)//2] for t in range(8)])
    calibration=[c for c in cases if not c['test']]
    reserve=[c for c in cases if c['test']]
    if not calibration or not reserve:
        raise ValueError('Insufficient viable combinations')
    X,Y,W=[],[],[]
    for c in calibration:
        for q in (0,1):
            X.extend(features(c,q))
            Y.extend(c['planner'][1][q])
            W.extend([(f[:n]==q).sum()]*8)
    tree=DecisionTreeRegressor(max_depth=4,min_samples_leaf=8,
            random_state=int(rng(125+2*j+k).integers(2**31))).fit(X,Y,sample_weight=W)
    d=np.array([c['dist'] for c in calibration if c['id']])
    def distance_rule(q):
        g=np.stack([c['planner'][1][q] for c in calibration if c['id']])-PRICE
        thresholds=np.array([(sign,t) for sign in (-1,1) for t in [-1,*np.unique(d),np.inf]])
        pred=thresholds[:,0,None]*d<=np.prod(thresholds,axis=1)[:,None]
        best=(pred@g).argmax(0)
        return thresholds[best]
    thresholds=np.stack([distance_rule(q) for q in (0,1)])
    values=[]
    summaries=[]
    # Validation policies are now fixed. Outcomes are read below only for scoring.
    for c in reserve:
        y=c['ok'][n:]
        i,s=np.indices(y.shape[:2])
        result={}
        for label,bit in modes.items():
            pol,g,bayes=c[label]
            def score(choice):
                seq=pol[bit[n:],choice,z[n:]]
                return y[i,s,seq].astype(float)
            early=score(4)
            late=np.stack([score(a) for a in ORDER],-1)
            def value(buy):
                return np.where(buy,early[...,None]-PRICE,late).mean((1,2))
            result[label]=value(g[bit[n:]]>PRICE)
            if label=='planner':
                result.update(wait=value(False),always=value(True),filter=value(bayes[f[n:]]>PRICE))
                t=thresholds[f[n:]]
                result['distance']=value(t[...,0]*c['dist']<=t[...,0]*t[...,1])
                direct=np.stack([tree.predict(features(c,q)) for q in (0,1)])
                result['direct']=value(direct[f[n:]]>PRICE)
                result['hindsight']=np.maximum(early[...,None]-PRICE,late).mean((1,2))
                result['early_success']=early.mean(1)
                result['blind']=score(0).mean(1)
                result['oracle']=y[i,s,c['ok'][:n].mean(0).argmax(1)[s]].mean(1)
        values.append(result)
        summaries.append(dict(id=c['id'],viable=bool((y.mean(0).max(1)>=.2).all()),
                              mean={a:b.mean() for a,b in result.items()}))
    diagnostics.update(fit_ids=[c['id'] for c in calibration],reserved=summaries)
    return diagnostics,{a:np.mean([v[a] for v in values],axis=0) for a in values[0]}


def summarize(task,j):
    records={}
    vals=[]
    for k,data in enumerate(inputs(task)):
        records[data[0]],v=condition(data,k,j)
        vals.append(v)
    combined={a:np.mean([v[a] for v in vals],0) for a in vals[0]}
    gen=rng(129+j)
    def stats(sel):
        x={k:a[sel] for k,a in combined.items()}
        n=len(x['planner'])
        weights=gen.multinomial(n,np.full(n,1/n),size=5000)/n
        def ci(a):
            return [a.mean(),*np.quantile(weights@a,[.025,.975])]
        return dict(means={k:a.mean() for k,a in x.items()},
                    delta={k:ci(x['planner']-a) for k,a in x.items()})
    allstats=stats(slice(None))
    delta=allstats['delta']
    passed=all(delta[k][0]>=.01 and delta[k][1]>0 for k in ('always','wait','filter','distance')) and delta['direct'][0]>0
    out=dict(conditions=records,overall=allstats,passes=bool(passed))
    if task=='walk':
        out.update(original_lag=stats(slice(16)),shifted_lag=stats(slice(16,None)))
    return out


if __name__=='__main__':
    print(json.dumps({t:summarize(t,j) for j,t in enumerate(('push','walk'))},allow_nan=False))
