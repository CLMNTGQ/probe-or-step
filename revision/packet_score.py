"""Exploratory measurement purchase at identical physical forks."""
import gzip
import json
from itertools import product
import numpy as np
from scipy.stats import t
from scipy.special import xlogy
from pilot import p, w, rng

C = .4


def walking():
    grid = {}
    for stem in ('approach','match','matched_validation','packet'):
        with gzip.open('revision/'+stem+'.jsonl.gz','rt') as f:
            for r in map(json.loads,f):
                if r['branch']!='0.2':
                    continue
                key = (r['seed'],r['support'],r['action'])
                assert key not in grid
                grid[key] = r
    ids = [*range(2026121300,2026121364),*range(2026121400,2026121464),
           *range(2026121500,2026121628)]
    keys = list(product(ids,w.SUPPORTS,range(16)))
    assert set(keys)==set(grid)
    def field(name):
        a = np.array([grid[k][name] for k in keys])
        assert np.isfinite(a).all()
        return a.reshape(256,2,16,*a.shape[1:])
    feat = field('feature')
    assert np.all(feat==feat[:,:,:1])
    y = w.outcome((None,field('dwell'),field('fallen')),w.DESIGN['goals']['turn25'],1,10)
    return np.log(feat[:,:,0].clip(1e-8)),y


def pushing():
    bank = p.generate_bank(p.MODES[:2])
    x = bank[None,:,1,:3]+rng(60).normal(size=(640,2,3))*p.SIGMA
    y = abs(bank[:,1,0,None]+bank[:,:7,0]-.13)<=p.RADIUS
    return x,np.broadcast_to(y,(640,2,7))


def gain(threshold,g):
    return threshold*(g-threshold/2)/C


def plan(prior,law,m):
    weights = prior[:,:,None]*law
    blind = prior@m
    full = weights.transpose(0,2,1)@m
    value = full.max(2).sum(1)-blind.max(1)
    assert value.min()>=-1e-12
    return blind.argmax(1),full.argmax(2),np.maximum(value,0)


def controls():
    q = np.array([[.5,.5],[.9,.1]])
    m = np.eye(2)
    assert np.allclose(plan(q,np.eye(2),m)[2],[.5,.1])
    assert np.allclose(plan(q,np.full((2,2),.5),m)[2],0)
    assert np.allclose(plan(q,np.eye(2),np.ones((2,2)))[2],0)
    costs = (np.arange(10000)+.5)*C/10000
    assert np.isclose(gain(.16,.3),np.maximum(0,(costs<.16)*(.3-costs)).mean())


def fit(x,y,idx,prior):
    train = x[idx]
    dist = ((x[:,:,None,:]-train.mean(0))/train.std((0,1)).clip(1e-9))**2
    z = dist.sum(-1).argmin(-1)
    freq = z[idx].mean(0)
    law = np.column_stack([1-freq,freq])
    m = y[idx].mean(0)
    blind,live,v = plan(prior,law,m)
    i,s = np.indices(prior.shape)
    z = z[64:]
    a = live[i,z]
    a = np.where(law.sum(0)[z]==0,blind[:,None],a)
    actual = y[64:]
    skip = (prior*actual[i,s,blind[:,None]]).sum(1)
    paid = (prior*actual[i,s,a]).sum(1)
    g = paid-skip
    def entropy(q):
        return -xlogy(q,q).sum(-1)/np.log(2)
    info = entropy(prior@law)-prior@entropy(law)
    # Descriptive, train the bit-to-utility conversion on calibration data only.
    scale = np.arange(101)/100
    thresholds = (scale[:,None]*info[None,:64]).clip(0,C)
    beta = scale[gain(thresholds,g[:64]).mean(1).argmax()]
    metrics = {}
    for delivery,label in [(1,'native'),(.9,'loss10')]:
        context = (delivery*v[64:]).clip(0,C)
        fixed = np.clip(delivery*g[:64].mean(),0,C)
        obs = delivery*g[64:]
        diff = gain(context,obs)-gain(fixed,obs)
        base = skip[64:].mean()
        metrics[label] = dict(skip=base,always=base+obs.mean()-C/2,
                              price_only=base+gain(fixed,obs).mean(),
                              contextual=base+gain(context,obs).mean(),
                              purchase_rate=context.mean()/C,price_only_rate=fixed/C,
                              delta=diff.mean(),gross=obs.mean(),low=obs.mean()-.01,high=obs.mean()-C)
        if delivery==1:
            primary = diff
            metrics[label].update(info_gain=base+gain((beta*info[64:]).clip(0,C),obs).mean(),
                                  calibrated_reward_per_bit=beta,
                                  fitted_oracle=(prior[64:]*actual[64:][np.arange(len(obs))[:,None],
                                                  np.arange(2),m.argmax(1)]).sum(1).mean(),
                                  packet_accuracy=(z[64:]==np.arange(2)).mean())
    return primary,metrics


def precision(d,stream):
    gen = rng(stream)
    centered = d-d.mean()
    rows = []
    for k in (16,32,64):
        cutoff = t.ppf(.975,k-1)
        means = []
        for _ in range(50):
            fits = gen.integers(len(d),size=(100,k,1))
            starts = gen.integers(d.shape[1],size=(100,k,128))
            sums = centered[fits,starts].cumsum(-1)
            means.append(sums[:,:,[7,15,31,63,127]]/np.array([8,16,32,64,128]))
        blocks = np.concatenate(means)
        se = blocks.std(1,ddof=1)/np.sqrt(k)
        lower = blocks.mean(1)-cutoff*se
        for j,n in enumerate([8,16,32,64,128]):
            rows.append(dict(K=k,n=n,N=k*n,null=(lower[:,j]>0).mean(),
                             power=((lower[:,j]+.01)>0).mean(),
                             degenerate=(se[:,j]==0).mean()))
    return rows


def evaluate(data,j):
    x,y = data
    u = rng(61+j).uniform(.1,.9,len(x)-64)
    prior = np.column_stack([1-u,u])
    gen = rng(63+j)
    scores = [fit(x,y,gen.integers(64,size=64),prior) for _ in range(64)]
    d = np.array([a for a,_ in scores])
    report = {name:{k:np.mean([m[name][k] for _,m in scores]) for k in row}
              for name,row in scores[0][1].items()}
    assert np.isclose(report['native']['delta'],d.mean())
    m = y[128:].mean(0)
    best = m.mean(0).max()
    opt = m==m.max(1,keepdims=True)
    report.update(n_validation=len(y)-128,prepurchase_accuracy=prior[64:].max(1).mean(),
                  best_fixed=best,oracle=m.max(1).mean(),oracle_gain=m.max(1).mean()-best,
                  optima=[np.flatnonzero(r).tolist() for r in opt],
                  disjoint=bool(~opt.all(0).any()),precision=precision(d,65+j))
    # Descriptive crossed bootstrap conditional on the two original development banks.
    gen = rng(67+j)
    r = gen.multinomial(len(d),np.ones(len(d))/len(d),size=5000)
    c = gen.multinomial(d.shape[1],np.ones(d.shape[1])/d.shape[1],size=5000)
    estimates = ((r@d)*c).sum(1)/d.size
    report['exploratory_interval'] = np.quantile(estimates,[.025,.975]).tolist()
    return report


if __name__ == '__main__':
    controls()
    results = dict(walk=evaluate(walking(),0),push=evaluate(pushing(),1))
    candidates = []
    for a,b in zip(results['walk']['precision'],results['push']['precision']):
        if all(r['null']<=.05 and r['power']>=.90 and not r['degenerate'] for r in (a,b)):
            candidates.append((a['N'],-a['K'],a['n']))
    if candidates:
        n,k,size = min(candidates)
        results['conditional_plan'] = dict(N=n,K=-k,per_block=size)
    print(json.dumps(results,indent=2,allow_nan=False))
