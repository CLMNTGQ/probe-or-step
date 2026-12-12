"""Post hoc controls only. Does the four-point prior explain the push result?"""
import json
from itertools import product
import numpy as np
from scipy.special import softmax
import consequence_data as data
from consequence_data import p


def continuous(v,truth,bins,extra):
    low,high = p.MODES.min(0),p.MODES.max(0)
    width = high-low
    grid = low-extra*width+((np.arange(bins)[:,None]+.5)/bins)*(1+2*extra)*width
    modes = np.array(list(product(*grid.T)))
    bank = p.generate_bank(modes)
    pos = bank[:,1:2,0]
    for k in range(3):
        pos = (pos[:,:,None]+bank[:,None,:7,0]).reshape(len(modes),-1)
    y = data.labels(np.abs(pos-.13)<=p.RADIUS,7)
    pred = []
    means = bank[:,1,:3]
    for packets in np.array_split(v.reshape(-1,3),32):
        lp = -.5*(((packets[:,None]-means)/p.SIGMA)**2).sum(-1)
        pred.append(softmax(lp,axis=-1)@np.concatenate(y,-1).astype(float))
    forecasts = np.split(np.concatenate(pred).reshape(*v.shape[:2],-1),[7,56],axis=-1)
    m = data.metrics(forecasts,truth)
    return dict(by_setting=m.mean(0).tolist(),
                shift=dict(zip(data.METRICS,m[:,4:].mean((0,1)))),
                familiar=dict(zip(data.METRICS,m[:,:4].mean((0,1)))))


def rank(pred,truth):
    # Exclude infeasible starts only from the rank diagnostic.
    p3 = pred[-1]
    order = np.argsort(-p3,axis=-1,kind='stable')
    hit = np.take_along_axis(truth[-1],order,axis=-1)
    quality = data.metrics(pred,truth)
    result = []
    for s in range(p3.shape[1]):
        first = order[:,s,0]
        feasible = hit[:,s].any(-1)
        rank = hit[:,s].argmax(-1)[feasible]+1
        counts = np.bincount(first,minlength=64)
        result.append([p3[:,s].max(-1).mean(),quality[:,s,-1].mean(),
                       quality[:,s,-2].mean(),rank.mean(),counts.max()/len(first)])
    return np.array(result)


def diagnose():
    from consequence_train import train
    _,_,_,v,truth = data.push()
    out = {'push':{f'{bins}_{extra}':continuous(v,truth,bins,extra)
                   for bins in (41,81) for extra in (0.,.5)}}
    x,y,future,v,truth = bank = data.walk()
    choices = data.baselines('walk',x,y,v)
    summaries = {}
    with np.load('revision/consequence_metrics.npz') as scores:
        for name in ('constant','filter','direct','jepa'):
            records = []
            for i,seed in enumerate(scores['walk_seed']):
                if name in choices:
                    pred = choices[name]
                else:
                    pred,_ = train(bank,name,int(seed))
                assert np.array_equal(data.metrics(pred,truth),scores['walk_'+name][i])
                records.append(rank(pred,truth))
                if name in choices:
                    break
            summaries[name] = np.mean(records,0).tolist()
    out['walk'] = dict(fields=['top_probability','success','lost_after_two','mean_first_hit_rank_if_feasible',
                                'modal_sequence_share'],by_setting=summaries)
    return out


if __name__=='__main__':
    print(json.dumps(diagnose(),indent=2,allow_nan=False))
