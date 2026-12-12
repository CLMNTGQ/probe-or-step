"""Brute-force independent check of nonanticipativity and all empirical maxima."""
import json
from itertools import product
import numpy as np
from timing_score import walk,push


def exhaustive(y,z):
    # Enumerate both packet-specific ordered sequences, then filter allowed policies.
    n = y.shape[-1]
    u,v = np.indices((n*n,n*n))
    shared_first = u//n==v//n
    table = y.reshape(-1,n*n)
    def score(signal):
        q = signal.ravel()
        return (table[q==0].sum(0)[u]+table[q==1].sum(0)[v])/len(table)
    s = score(z)
    return [s.max(),s[shared_first].max(),np.diag(s).max(),
            score(np.tile([0,1],(len(y),1))).max()]


def check(task,data,report):
    x,mid,y,gates,_ = data
    n = len(y)//2
    scale = x[:n].std((0,1)).clip(1e-10)
    norm = [np.linalg.norm((x-x[:n,s].mean(0))/scale,axis=-1) for s in [0,1]]
    z = (norm[1]<norm[0]).astype(int)
    assert len(report['gates'])==len(gates)
    wins = []
    for r,(center,radius) in zip(report['gates'],gates):
        ok = y if center is None else y & (abs(mid-center)<=radius)
        for key,idx in [('design',slice(0,n)),('optimistic',slice(n,None))]:
            assert np.allclose(exhaustive(ok[idx],z[idx]),r[key])
        values = []
        for j,policy in enumerate(r['policies']):
            if j==1:
                assert policy[0][0]==policy[1][0]
            if j==2:
                assert policy[0]==policy[1]
            values.append(np.mean([ok[i,s,*policy[s if j==3 else z[i,s]]]
                                   for i,s in product(range(n,2*n),range(2))]))
        assert np.allclose(values,r['validation'])
        if r['design_viable']:
            wins.append([r[key][0]-r[key][1] for key in ['design','validation','optimistic']])
    print(task,len(gates),'verified. Viable gain minima / maxima',np.min(wins,0),np.max(wins,0))


if __name__=='__main__':
    with open('revision/timing.json') as f:
        reports=json.load(f)
    for task,bank in [('walk',walk),('push',push)]:
        check(task,bank(),reports[task])
