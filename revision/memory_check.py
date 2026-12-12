"""Post hoc diagnostic. Never use retrospective validation policies for deployment."""
import json
import numpy as np
from memory_score import fit, inputs, groups, ORDER, PRICE
from recovery_score import sequences, RIGHTS


def exhaustive(joint,size,pol):
    seq = sequences(size)
    scores = joint[0,:,None]+joint[1,None,:]
    for mask,(a,b) in zip(RIGHTS,pol):
        allowed = np.ones_like(scores,bool)
        for t in range(3):
            if not (mask & (1<<t)):
                allowed &= seq[:,None,t]==seq[None,:,t]
        best = np.where(allowed,scores,-1).argmax()
        assert a*len(seq)+b==best
    assert pol[0,0]==pol[0,1]


def inspect(data,ref):
    name,n,fast,full,mid,ok,gates,_ = data
    assert name==ref['condition']
    def bit(a):
        means = a[:n].mean((0,1))
        scale = a[:n].std((0,1,2)).clip(1e-10)
        d = [np.square((a-m)/scale).sum(-1) for m in means]
        return (d[1]<d[0]).astype(int)
    f,z = bit(fast),bit(full)
    size = mid.shape[-1]
    result = []
    for case in ref['cases']:
        center,tol = gates[case['id']]
        y = ok & (abs(mid-center)<=tol).repeat(size**2,axis=-1)
        pol,g,b = fit(y[:n],f[:n],z[:n],groups(size))
        hist,free = np.indices((2,2))
        for h,q in zip(hist.flat,free.flat):
            mask = f[:n,h]==q
            if not mask.any():
                mask[:] = True
            joint = np.stack([y[:n,h][mask & (z[:n,h]==v)].sum(0) for v in (0,1)])
            exhaustive(joint,size,pol[h,q])
        i,h,s = np.indices(f[n:].shape)
        q = f[n:]
        def score(t):
            return y[n:][i,h,s,pol[h,q,t,z[n:]]].astype(float)
        early = score(4)[...,None]-PRICE
        wait = np.stack([score(t) for t in ORDER],-1)
        def value(buy):
            return np.where(buy,early,wait).mean()
        informed = g[h,q]>PRICE
        filt = b[h,q]>PRICE
        pooled = g[2,q]>PRICE
        # Maximize empirical totals within public cells. Neither support,
        # reset, future outcome nor the paid bit indexes the purchase table.
        ceiling = 0.
        for a in range(2):
            for v in range(2):
                mask = (h==a)&(q==v)
                ceiling += np.maximum(early[mask].sum(0),wait[mask].sum(0)).sum()/wait.size
        assert np.isclose(value(informed),case['means']['planner'])
        assert np.isclose(value(filt),case['means']['filter'])
        assert ceiling+1e-10>=max(value(informed),value(filt),value(pooled))
        result.append([ceiling,value(filt),value(informed),value(pooled),(informed!=filt).mean()])
    return np.mean(result,0)


if __name__=='__main__':
    with open('revision/memory.json') as file:
        scores = json.load(file)
    out = {}
    for task,record in scores.items():
        rows = [inspect(data,ref) for data,ref in zip(inputs(task),record['conditions'],strict=True)]
        upper,filt,planner,pooled,disagree = np.mean(rows,0)
        out[task] = dict(retrospective=upper,filter=filt,margin_points=100*(upper-filt),
                         history_blind_purchase_only=pooled,purchase_effect_points=100*(planner-pooled),
                         filter_disagreement=disagree,
                         exhaustive_policy_checks=sum(len(c['cases'])*4*5 for c in record['conditions']))
    print(json.dumps(out,indent=2))
