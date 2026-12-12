"""Integrity checks and descriptive within-setting error ranking."""
import json
import sys
import numpy as np
from scipy.stats import rankdata
from scipy.special import softmax
from feedback_data import load,p
from feedback_references import grid
from feedback_score import observations


def auc(x,y):
    # Positive labels mean a correctable open-loop failure.
    n = y.sum()
    if not 0<n<len(x):
        return None
    return (rankdata(x)[y].sum()-n*(n+1)/2)/(n*(len(x)-n))


def rank(task,archive):
    first,seeds,surprise,actions,possible,outcome,lost = observations(task,archive)
    base,adapt = outcome['keep'],outcome['error']
    changed = actions['keep']!=actions['error']
    truth = load(task)[-1]
    n,m,size,tails = truth.shape
    # Rebuild the realized scores from flattened action indices.
    for k,j in actions.items():
        plan = first.astype(int)*tails+j
        flat = truth.reshape(n,m,-1)
        for i in range(len(first)):
            hit = np.take_along_axis(flat,plan[i,...,None],-1)[...,0]
            assert np.array_equal(hit,outcome[k][i])
    assert np.all((base!=adapt)<=changed)
    assert np.all((~base&adapt) <= (possible&~base))
    def subset(cols):
        initial = base[:,:,cols]
        final = adapt[:,:,cols]
        eligible = possible[:,:,cols]
        failure = eligible&~initial
        switched = failure&changed[:,:,cols]
        cells = []
        for s in cols:
            scores = []
            for i in range(len(first)):
                ok = possible[i,:,s]
                scores.append(auc(surprise[i,ok,s],~base[i,ok,s]))
            cells.append(scores)
        usable = [v for row in cells for v in row if v is not None]
        return dict(total=initial.size,initial=initial.sum(),feasible=eligible.sum(),
                    correctable=failure.sum(),switched=switched.sum(),
                    rescued=(~initial&final).sum(),spoiled=(initial&~final).sum(),
                    mean_auc=np.mean(usable) if usable else None,cells=len(usable),
                    auc_by_setting_fit=cells)
    return dict(familiar=subset(range(m//2)),shift=subset(range(m//2,m)))


def physics_check(archive):
    # Independent scalar-plan recomputation from the equations for sampled rows.
    _,_,_,v,w,_ = load('push')
    modes,bank = grid()
    first = archive['push_first']
    count = 0
    for i in range(5):
        for j in (0,255,511):
            for s in range(v.shape[1]):
                a = first[i,j,s]
                pos = (bank[:,1,0]+bank[:,a,0])[:,None,None]+bank[:,None,:7,0]+bank[:,:7,None,0]
                ok = (abs(pos.reshape(len(bank),-1)-.13)<=p.RADIUS).astype(float)
                lp = -.5*(((bank[:,1,:3]-v[j,s,0])/p.SIGMA)**2).sum(1)
                for key in ('grid0','grid'):
                    if key=='grid':
                        lp -= .5*(((bank[:,a,:3]-w[j,s,a,0])/p.SIGMA)**2).sum(1)
                    scores = softmax(lp)@ok
                    choice = archive['push_'+key][i,j,s]
                    assert scores.max()-scores[choice]<1e-12
                    count += 1
    return count


if __name__=='__main__':
    assert auc(np.array([1.,2.,3.]),np.array([False,True,True]))==1
    assert auc(np.ones(3),np.array([False,True,True]))==.5
    with np.load(sys.argv[1]) as archive:
        results = {t:rank(t,archive) for t in ('walk','push')}
        results['checked_grid_choices'] = physics_check(archive)
    print(json.dumps(results,default=lambda v:v.item(),indent=2,allow_nan=False))
