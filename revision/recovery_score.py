"""Empirical scheduling reference on three commands. No held-out evaluation."""
from itertools import product
import json
import numpy as np
from pilot import p,rng

PRICE = .05
# bits 0,1,2 identify commands 1,2,3 which may depend on the packet
RIGHTS = (0,2,4,6,7)
# delay 1 then 2, both with masks none / second / third / both
ORDER = np.array([0,1,2,3,0,0,2,2])
NAMES = ['locked','second','third','both','early','support']


def banks(task):
    if task=='walk':
        with np.load('revision/recovery.npz') as data:
            assert np.array_equal(data['seeds'],np.arange(2026121900,2026121996))
            x,mid,e = (data[key] for key in ('x','mid','errors'))
        assert e.shape==(96,3,64,3) and np.isfinite(e).all()
        ok = (e[...,0]<=.01)&(e[...,1]<=np.deg2rad(10))&(e[...,2]>=.5)
        gates = [(None,None)]+[(i/100,t) for i in range(13) for t in [.01,.02]]
        for k,tau in enumerate(['0.065','0.050'],1):
            yield tau,np.log(x[:,[0,k]].clip(1e-8)),mid[:,[0,k]],ok[:,[0,k]],gates,.15
    else:
        noise = rng(110).normal(size=(1024,2,3))*p.SIGMA
        gates = [(None,None)]+[(i/100,t) for i in range(-10,41) for t in [.025,.05]]
        for mass in [.80,1.12]:
            bank = p.generate_bank(p.MODES[p.MODES[:,0]==mass])
            x = bank[None,:,1,:3]+noise
            dx = bank[:,:7,0]
            mid = bank[:,1,0,None]+dx
            end = mid[:,:,None,None]+dx[:,None,:,None]+dx[:,None,None,:]
            ok = abs(end.reshape(2,-1)-.13)<=p.RADIUS
            yield str(mass),x,np.broadcast_to(mid,(1024,2,7)),np.broadcast_to(ok,(1024,2,343)),gates,.13


def sequences(n):
    return np.array(list(product(range(n),repeat=3)))


def groups(n):
    seq = sequences(n)
    out = []
    for mask in RIGHTS:
        fixed = [i for i in range(3) if not mask & (1<<i)]
        if not fixed:
            out.append(np.arange(len(seq))[None,:])
        else:
            codes = seq[:,fixed] @ (n**np.arange(len(fixed)))
            out.append(np.argsort(codes,kind='stable').reshape(-1,n**(3-len(fixed))))
    return out


def optimize(joint,group):
    # For each shared commitment choose the independent best sequence per signal.
    best = np.stack([group[np.arange(len(group)),row[group].argmax(1)] for row in joint])
    score = joint[0,best[0]]+joint[1,best[1]]
    key = best[0]*joint.shape[1]+best[1]
    j = np.lexsort((key,-score))[0]
    return best[:,j],int(score[j])


def fit(bank):
    name,x,mid,ok,gates,goal = bank
    assert np.isfinite(x).all() and np.isfinite(mid).all()
    n = len(x)//2
    train = x[:n]
    z = ((((x[:,:,None,:]-train.mean(0))/train.std((0,1)).clip(1e-10))**2).sum(-1)).argmin(-1)
    groups_by_mask = groups(mid.shape[-1])
    records = []
    for i,(center,tol) in enumerate(gates):
        allowed = np.ones_like(mid,dtype=bool) if i==0 else abs(mid-center)<=tol
        y = ok[:n] & allowed[:n].repeat(mid.shape[-1]**2,axis=-1)
        support_counts = y.sum(0)
        joint = np.stack([y[z[:n]==s].sum(0) for s in range(2)])
        policies,scores = zip(*(optimize(joint,g) for g in groups_by_mask))
        a,b,c,d,e = scores
        assert a==joint.sum(0).max() and a<=min(b,c)<=max(b,c)<=d<=e
        records.append(dict(id=i,center=center,radius=tol,viable=bool((support_counts.max(1)>=.2*n).all()),
                            policies=np.vstack([*policies,support_counts.argmax(1)]).tolist(),
                            fit=[s/(2*n) for s in scores]+[support_counts.max(1).sum()/(2*n)]))
    valid = [r for r in records if r['viable']]
    if not valid:
        return dict(name=name,records=records,valid=valid)
    f = np.array([r['fit'] for r in valid])
    g = f[:,4,None]-f[:,ORDER]-PRICE
    dist = np.array([abs(goal-r['center']) if r['id'] else np.nan for r in valid])
    choices = np.array([sign*dist<=sign*t for t in [-1,*np.unique(dist[np.isfinite(dist)]),np.inf]
                        for sign in (-1,1)])
    distance = np.stack([max(choices,key=lambda a:((a*v).sum(),-a.sum())) for v in g.T],1)
    distance[~np.isfinite(dist)] = g[~np.isfinite(dist)]>0
    rules = dict(planner=g>0,distance=distance,buy=np.ones_like(g,bool),wait=np.zeros_like(g,bool))
    return dict(name=name,records=records,valid=valid,z=z[n:],mid=mid[n:],ok=ok[n:],rules=rules,g=g)


def score(state):
    z,mid,ok = (state[k] for k in ('z','mid','ok'))
    i,s = np.indices(z.shape)
    actual = []
    for r in state['records']:
        allowed = np.ones_like(mid,dtype=bool) if not r['id'] else abs(mid-r['center'])<=r['radius']
        y = ok & allowed.repeat(mid.shape[-1]**2,axis=-1)
        result = np.stack([y[i,s,np.array(row)[s if j==5 else z]].mean(1)
                           for j,row in enumerate(r['policies'])])
        r['validation'] = result.mean(1).tolist()
        r['still_viable'] = bool((y.mean(0).max(1)>=.2).all())
        if r['viable']:
            actual.append(result)
    return np.stack(actual)


def task_report(task):
    states = [fit(b) for b in banks(task)]
    report = dict(physics={s['name']:dict(gates=s['records'],viable=len(s['valid'])) for s in states})
    if any(not s['valid'] for s in states):
        report['status']='unresolved'
        return report
    avg = np.mean([s['g'].mean(0) for s in states],axis=0)
    for s in states:
        for label,rule in [('delay',np.repeat(avg.reshape(2,4).mean(1)>0,4)),('mask',avg>0)]:
            s['rules'][label] = np.broadcast_to(rule,s['g'].shape)
    n = len(states[0]['z'])
    weights = rng(111 if task=='walk' else 112).multinomial(n,np.full(n,1/n),size=5000)/n
    def ci(a):
        return [a.mean(),*np.quantile(weights@a,[.025,.975])]
    def compare(values):
        return {key:dict(net=ci(a),planner_minus=ci(values['planner']-a)) for key,a in values.items()}
    for subset in ('all','editable'):
        report[subset]={}
    for st in states:
        actual = score(st)
        out = report['physics'][st['name']]
        out['retained'] = sum(r['still_viable'] for r in st['valid'])
        out['decode'] = (st['z']==np.arange(2)).mean()
        out['success'] = dict(zip(NAMES,actual.mean((0,2)).tolist()))
        out['correction_over_locked'] = {NAMES[j]:ci((actual[:,j]-actual[:,0]).mean(0)) for j in (1,2,3)}
        out['rules'] = {}
        late = actual[:,ORDER]
        early = actual[:,4,None]-PRICE
        valid_net = (early-late).mean(-1)
        out['flips'] = {}
        for j in (1,2,3):
            candidates = (st['g'][:,0]>0)&(st['g'][:,j]<0)
            repeat = (valid_net[:,0]>0)&(valid_net[:,j]<0)
            out['flips'][NAMES[j]] = [int(candidates.sum()),int((candidates&repeat).sum())]
        for r,v,row in zip(st['valid'],valid_net,range(len(st['valid']))):
            r['net_early'] = v.tolist()
            r['buy'] = {key:mask[row].astype(int).tolist() for key,mask in st['rules'].items()}
        for subset,idx in [('all',np.arange(8)),('editable',np.flatnonzero(ORDER))]:
            values = {key:np.where(mask[:,idx,None],early,late[:,idx]).mean((0,1))
                      for key,mask in st['rules'].items()}
            out['rules'][subset] = compare(values)
            for key,v in values.items():
                report[subset][key] = report[subset].get(key,0)+v/len(states)
    for subset in ('all','editable'):
        report[subset] = compare(report[subset])
    effect = report['all']['distance']['planner_minus']
    report['passes'] = bool(effect[0]>=.01 and effect[1]>0)
    return report


if __name__=='__main__':
    out = dict(order=NAMES,price=PRICE,schedule_indices=ORDER.tolist(),
               walk=task_report('walk'),push=task_report('push'))
    print(json.dumps(out,allow_nan=False))
