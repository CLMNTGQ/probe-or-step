"""Development only. Run from repository root with python revision/pilot.py."""
import gzip
import json
import sys
from itertools import product
from pathlib import Path

import numpy as np
from scipy.stats import t

sys.path.insert(0, str(Path.cwd() / 'experiments'))
from microduck import bayes as w
from sequential_pushing import experiment as p


def rng(stream):
    return np.random.default_rng([20261212, 3, 0, stream])


def walking():
    with gzip.open('research/microduck-sim/rollouts.jsonl.gz', 'rt') as f:
        grid = {(r['seed'], r['support'], r['branch'], r['action']): r
                for r in map(json.loads, f) if 0 <= r['seed'] < 64}
    assert len(grid) == 64*12
    data = [w.per_branch(grid, range(64), b) for b in w.BRANCHES]
    x = np.stack([d[0] for d in data], 1)
    cfg = w.DESIGN
    opts = list(product(cfg['goals'], cfg['position_cm'], cfg['heading_deg']))
    def success(o):
        g, cm, deg = o
        return np.stack([w.outcome(d, cfg['goals'][g], cm, deg) for d in data], 1)
    return x, opts, success


def pushing():
    a = p.generate_bank(p.MODES[:2])[:, [1,7]].transpose(1,0,2)
    x = a[None,:,:,:3] + rng(1).normal(size=(1024,2,2,3))*p.SIGMA
    end = a[:,:,0,None] + p.generate_bank(p.MODES[:2])[None,:,:7,0]
    def success(g):
        return np.broadcast_to(abs(end-g) <= p.RADIUS, (1024,2,2,7))
    return x, list(np.arange(1,61)/100), success


def summary(m):
    base = m.mean(1).max(1)
    oracle = m.max(2).mean(1)
    return base, oracle, oracle-base


def rank(m):
    base, _, gain = summary(m)
    return min(gain), sum(gain), -sum(abs(base-.5))


def decode(train, x):
    scale = train.std((0,2)).clip(1e-10)
    dist = ((x[:,:,:,None,:]-train.mean(0)[:,None,:,:])/scale[:,None,None,:])**2
    return dist.sum(-1).argmin(-1)


def likelihood(z, lost):
    q = z.mean(0)
    return np.stack([(1-q)*(1-lost[:,None]), q*(1-lost[:,None]),
                     np.broadcast_to(lost[:,None], q.shape)], -1)


def gates(x, y, n, lost):
    z = decode(x[:n], x)
    fit = y[:n].mean(0)
    m = y[n:].mean(0)
    base, oracle, gain = summary(m)
    opt = m == m.max(-1, keepdims=True)
    stats = []
    for b in range(2):
        law = likelihood(z[:n],lost)[b]
        policy = (law.T @ fit[b]).argmax(1)
        yy = y[n:,b]
        i,s = np.indices(yy.shape[:2])
        acc = (z[n:,b] == s).mean()
        value = (1-lost[b])*yy[i,s,policy[z[n:,b]]].mean()+lost[b]*yy[:,:,policy[2]].mean()
        stats.append(dict(raw=acc, decoding=(1-lost[b])*acc+lost[b]*.5,
                          constant=base[b], oracle=oracle[b], gain=gain[b],
                          optimal=[np.flatnonzero(row).tolist() for row in opt[b]],
                          disjoint=bool(~opt[b].all(0).any()), policy=value,
                          oracle_over_policy=oracle[b]-value))
    diff = stats[1]['policy']-stats[0]['policy']
    return dict(branches=stats, net=[diff-.01, diff-.40])


def switches(m, law, prior, cost):
    def score(b, blind, k, linear):
        lik = np.ones((2,1)) if blind else law[b]
        mass = np.column_stack([1-prior,prior])[:,:,None]*lik
        prob = mass.sum(1)
        post = mass[:,1]/prob.clip(1e-12)
        def value(q):
            return (m[b,0]+q[...,None]*(m[b,1]-m[b,0])).max(-1)
        if not k:
            v = value(post)
        elif linear:
            grid = np.linspace(0,1,k+1)
            v = np.interp(post,grid,value(grid))
        else:
            v = value(np.rint(k*post)/k)
        return (prob*v).sum(1)
    events = []
    for k, linear in [(4,False),(16,False),(64,False),(4,True),(0,False)]:
        direct = score(0,False,k,linear)
        events.append((score(1,False,k,linear)-cost > direct) &
                      (score(1,True,k,linear)-cost <= direct))
    return events[0].astype(int)+np.all(events,axis=0)


def pilot(x,y,n,lost,stream):
    gen = rng(stream)
    u = gen.uniform(.1,.9,n)
    state = (gen.random(n)<u).astype(int)
    cost = gen.uniform(0,.4,n)
    missing = gen.random(n)<lost[1]
    out, counts = [], []
    for _ in range(64):
        idx = gen.integers(n,size=n)
        z = decode(x[idx],x)
        law = likelihood(z[idx],lost)
        m = y[idx].mean(0)
        def evaluate(i, prior, s, c, mask):
            cell = switches(m,law,prior,c)
            packet = np.where(mask,2,z[i,1,s])
            weights = np.column_stack([1-prior,prior])
            posterior = weights*law[1].T[packet]
            posterior[posterior.sum(1)==0] = weights[posterior.sum(1)==0]
            a = (posterior @ m[1]).argmax(1)
            b = (weights @ m[1]).argmax(1)
            return cell, y[i,1,s,a].astype(float)-y[i,1,s,b]
        # Monte Carlo calibration from design resets only, conditional on the fitted bank.
        v = gen.uniform(.1,.9,2048)
        cells, target = evaluate(gen.integers(n,size=len(v)), v, (gen.random(len(v))<v).astype(int),
                                 gen.uniform(0,.4,len(v)), gen.random(len(v))<lost[1])
        def avg(mask, fallback):
            return target[mask].mean() if mask.any() else fallback
        a = avg(cells==0,target.mean())
        b = avg(cells>0,target.mean())
        pred = np.array([a,avg(cells==1,b),avg(cells==2,b)])
        cell, actual = evaluate(np.arange(n,2*n),u,state,cost,missing)
        counts.append(np.bincount(cell,minlength=3))
        out.append((actual-np.where(cell,b,a))**2-(actual-pred[cell])**2)
    return np.array(out), np.array(counts)


def power(d, counts, stream):
    report = dict(cells=counts.sum(0).tolist(), mean=d.mean(),
                  distinct_starts_with_nonzero_d=int(np.any(d!=0,axis=0).sum()))
    if not counts.sum(0)[1:].all() or not d.std():
        return dict(report, status='unidentified')
    gen = rng(stream)
    d = d-d.mean()
    rows = []
    for k in (8,16,32):
        for n in (128,256,512,1024,2048,4096):
            # Multinomial multiplicities are equivalent to drawing full axes with replacement.
            r = gen.multinomial(k,np.full(len(d),1/len(d)),size=2000)
            c = gen.multinomial(n,np.full(d.shape[1],1/d.shape[1]),size=2000)
            a,b = c@d.T/n,r@d/k
            mu = (r*a).sum(1)/k
            var = (r*(a-mu[:,None])**2).sum(1)/(k*(k-1)) + (c*(b-mu[:,None])**2).sum(1)/(n*(n-1))
            lower = mu-t.ppf(.95,k-1)*np.sqrt(var)
            rows.append([k,n,(lower>0).mean(),(lower>-.0025).mean()])
    return dict(report, columns=['K','N','null','power'], simulation=rows)


if __name__ == '__main__':
    report = {}
    for j, (name, task) in enumerate([('walk',walking),('push',pushing)]):
        x, opts, success = task()
        n = len(x)//2
        choice = max(opts,key=lambda o:rank(success(o)[:n].mean(0)))
        result = report[name] = dict(choice=choice,design_rank=rank(success(choice)[:n].mean(0)))
        for h, (label, lost) in enumerate([('native',np.zeros(2)),('intermittent',np.array([.6,.1]))]):
            y = success(choice)
            r = result[label] = gates(x,y,n,lost)
            if not j:
                r['original'] = gates(x,success(w.DESIGN['primary']),n,lost)
            d, counts = pilot(x,y,n,lost,10+2*j+h)
            r['precision'] = power(d,counts,20+2*j+h)
    print(json.dumps(report,indent=2,allow_nan=False))
