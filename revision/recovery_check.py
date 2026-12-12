"""Cross-check every design optimum by enumerating pairs of contingent sequences."""
from itertools import product
import json
import numpy as np
from recovery_score import banks, groups, optimize, PRICE


def controls():
    seq = np.array(list(product(range(2),repeat=3)))
    for slot in range(3):
        q = (seq[:,slot][None,:]==np.arange(2)[:,None]).astype(int)
        score = [optimize(q,g)[1] for g in groups(2)]
        truth = [[1,1,1,1,2],[1,2,1,2,2],[1,1,2,2,2]][slot]
        assert score==truth
    assert all(optimize(np.ones((2,8)),g)[1]==2 for g in groups(2))


def check(task,report):
    paired, gaps = [], []
    for name,x,mid,ok,gates,goal in banks(task):
        n = len(x)//2
        scale = np.std(x[:n],axis=(0,1))
        d = [np.linalg.norm((x-x[:n,s].mean(0))/scale,axis=-1) for s in range(2)]
        z = (d[1]<d[0]).astype(int)
        seq = np.array(list(product(range(mid.shape[-1]),repeat=3)))
        same = seq[:,None,:]==seq[None,:,:]
        constraints = [same.all(2),same[:,:,[0,2]].all(2),same[:,:,:2].all(2),
                       same[:,:,0],np.ones(same.shape[:2],bool)]
        rows = report['physics'][name]['gates']
        assert len(rows)==len(gates)
        scores = []
        for r,(ctr,tol) in zip(rows,gates):
            y = ok if ctr is None else ok & (abs(mid[:,:,seq[:,0]]-ctr)<=tol)
            a,b = (y[:n][z[:n]==i].sum(0) for i in [0,1])
            matrix = np.add.outer(a,b)
            for k,mask in enumerate(constraints):
                best = np.where(mask,matrix,-1).argmax()
                pair = np.unravel_index(best,matrix.shape)
                assert list(pair)==r['policies'][k]
                assert matrix[pair]/(2*n)==r['fit'][k]
            assert np.array_equal(y[:n].sum(0).argmax(1),r['policies'][5])
            v = np.stack([np.array([y[i,s,pol[s if k==5 else z[i,s]]]
                         for i,s in product(range(n,2*n),range(2))]).reshape(n,2).mean(1)
                         for k,pol in enumerate(r['policies'])])
            assert np.allclose(v.mean(1),r['validation'])
            if r['viable']:
                delayed = v[[0,1,2,3,0,0,2,2]]
                scores.append([np.where(np.array(r['buy'][rule])[:,None],v[4]-PRICE,delayed).mean()
                               for rule in ('planner','distance')])
        print(task,name,len(rows),'gates checked, viable',len(scores))
        paired.append(np.mean(scores,axis=0))
        # Post hoc ceiling on this validation bank for a buyer that sees only
        # condition, gate and schedule. Keep the two continuation policies fixed.
        viable = [r for r in rows if r['viable']]
        x = np.array([r['net_early'] for r in viable])
        b = np.array([r['buy']['distance'] for r in viable])
        gaps.append(np.mean(np.maximum(x,0)-b*x))
    print(task, 'post hoc headroom over distance (points)',100*np.mean(gaps))
    a,b = np.mean(paired,axis=0)
    assert np.isclose(a-b,report['all']['distance']['planner_minus'][0])


if __name__=='__main__':
    controls()
    with open('revision/recovery.json') as f:
        results = json.load(f)
    for task in ('walk','push'):
        check(task,results[task])
