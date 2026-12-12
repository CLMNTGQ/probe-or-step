"""Development only. Integrate prices, cross menus within reset, keep pools paired."""
import json
from itertools import combinations
import numpy as np
from scipy.special import xlogy
from menu_model import data,rng
from packet_score import C,gain,plan,controls


def interval(x,gen):
    x = np.atleast_2d(x)
    k,n = x.shape
    r = gen.multinomial(k,np.ones(k)/k,size=5000)
    c = gen.multinomial(n,np.ones(n)/n,size=5000)
    b = ((r@x)*c).sum(1)/x.size
    return [x.mean(),*np.quantile(b,[.025,.975])]


def study(task,j):
    x,y,_ = data(task)
    vx,vy,_ = data(task,True)
    train = x[:64]
    def decode(a):
        return ((((a[:,:,None,:]-train.mean(0))/train.std((0,1)).clip(1e-9))**2).sum(-1)).argmin(-1)
    f = decode(train).mean(0)
    law = np.column_stack([1-f,f])
    m = y[:64].mean(0)
    n = m.shape[-1]
    fits = np.load('revision/menu_'+task+'.npz')
    models = np.concatenate([m[None],fits['probs']])
    def context(a,b,stream):
        u = rng(stream).uniform(.1,.9,len(a))
        prior = np.column_stack([1-u,u])
        def ent(q):
            return -xlogy(q,q).sum(-1)/np.log(2)
        return prior,decode(a),b,ent(prior@law)-prior@ent(law)
    cal = context(x[64:128],y[64:128],85+j)
    sel = context(x[128:256],y[128:256],87+j)
    val = context(vx,vy,89+j)
    gen = rng(91+j)
    def evaluate(ctx,menu):
        prior,z,obs,info = ctx
        a,b,v = plan(prior,law,m[:,menu])
        i,s = np.indices(prior.shape)
        a,b = menu[a],menu[b]
        chosen = np.where(law.sum(0)[z]>0,b[i,z],a[:,None])
        skip = (prior*obs[i,s,a[:,None]]).sum(1)
        g = (prior*obs[i,s,chosen]).sum(1)-skip
        # The reader is shared. Only predicted success varies across candidates.
        forecast = sum(prior[:,h]*law[h,l]*(models[:,h,b[:,l]]-models[:,h,a])
                       for h in range(2) for l in range(2))
        assert np.allclose(forecast[0],v)
        return skip,g,forecast
    full = np.arange(n)
    _,g,pred = evaluate(sel,full)
    err = ((pred[1:]-g)**2).mean(1)
    scores = np.stack([fits['tracking'],err,fits['latent']],axis=1).reshape(8,8,3)
    pools,winners = [],[]
    for k,row in enumerate(scores):
        best = row[:,0].min()
        eligible = np.flatnonzero(row[:,0]<=best+max(best*.05,.0001))
        win = [int(eligible[row[eligible,col].argmin()]) for col in (1,2)] if len(eligible)>1 else []
        pools.append(dict(scores=row.tolist(),eligible=eligible.tolist(),winners=win))
        if win:
            winners.append(np.array(win)+k*8)
    for h in full:
        _,g,v = evaluate(val,np.array([h]))
        assert not g.any() and not v.any()
    pairs = np.array(list(combinations(full,2)))
    viable = (m[:,pairs].max(2)>=.2).all(0)
    report = dict(n=len(vx),pairs=len(pairs),viable=int(viable.sum()),
                  fitted_impossible=int((m[:,pairs].max((0,2))==0).sum()),
                  observed_impossible=int((vy[:,:,pairs].max((0,1,3))==0).sum()),
                  singleton_controls=n,score_columns=['tracking','value','embedding'],pools=pools)
    def group(menus):
        calib = np.stack([evaluate(cal,menu)[1] for menu in menus])
        base,g,v = [np.stack(values) for values in zip(*(evaluate(val,menu) for menu in menus))]
        grid = np.arange(101)/100
        thresholds = (grid[:,None]*cal[3]).clip(0,C)
        obj = gain(thresholds[None],calib[:,None,:]).mean(-1)
        local = grid[obj.argmax(1)]
        global_weight = grid[obj.mean(0).argmax()]
        tv = v[:,0].clip(0,C)
        rules = dict(skip=np.zeros_like(g),always=np.full_like(g,C),
                     price=np.full_like(g,calib.mean().clip(0,C)),
                     menu_price=np.broadcast_to(calib.mean(1)[:,None].clip(0,C),g.shape),
                     info=np.broadcast_to((global_weight*val[3]).clip(0,C),g.shape),
                     menu_info=(local[:,None]*val[3]).clip(0,C),bayes=tv,
                     ensemble=v[:,1:].mean(1).clip(0,C))
        policy = {k:base+gain(t,g) for k,t in rules.items()}
        i = np.arange(len(vx))
        hi,lo = tv.argmax(0),tv.argmin(0)
        def aggregate(mask):
            u = {k:a[mask].mean(0) for k,a in policy.items()}
            out = dict(utility={k:a.mean() for k,a in u.items()},
                       buy={k:a[mask].mean()/C for k,a in rules.items()},
                       rate_range={k:np.ptp(a[mask],axis=0).mean()/C for k,a in rules.items()},
                       contrasts={k:interval(u['bayes']-a,gen) for k,a in u.items() if k!='bayes'})
            if len(winners)==8:
                a,b = np.array(winners).T
                def score(indices):
                    t = v[mask][:,indices+1].clip(0,C)
                    return (base[mask,None,:]+gain(t,g[mask,None,:])).mean(0)
                qa,qb = score(a),score(b)
                out['B'] = dict(value=qa.mean(),embedding=qb.mean(),same=int((a==b).sum()),
                                by_pool=(qa-qb).mean(1).tolist(),delta=interval(qa-qb,gen),
                                versus_bayes=interval(qa-u['bayes'],gen))
            return out
        result = aggregate(slice(None))
        if len(menus)>1:
            result.update(hi_lo=interval(g[hi,i]-g[lo,i],gen),high=g[hi,i].mean(),low=g[lo,i].mean(),
                          menu_details=[dict(ids=menu.tolist(),gross=g[k].mean(),bayes=policy['bayes'][k].mean(),
                                        info=policy['info'][k].mean(),menu_info=policy['menu_info'][k].mean())
                                        for k,menu in enumerate(menus)])
            if viable.any():
                result['viable'] = aggregate(viable)
        return result
    report['full'] = group([full])
    report['all_pairs'] = group(pairs)
    return report


if __name__=='__main__':
    controls()
    print(json.dumps({task:study(task,j) for j,task in enumerate(('walk','push'))},indent=2,allow_nan=False))
