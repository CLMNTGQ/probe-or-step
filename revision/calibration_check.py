"""Exploratory diagnostics only. Keep the original screen unchanged."""
from pathlib import Path
import json
import sys
import numpy as np
from calibration import walk, push, decoder, channel
from window_data import best


def se(x):
    return [float(x.mean()),float(x.std(ddof=1)/np.sqrt(len(x)))]


def check(task,fit,val,expected):
    # Score the actual choice from the joint empirical table by explicitly
    # averaging over the two states and their two possible observations.
    ft,vt = [d['hit'][:,:2].astype(float) for d in (fit,val)]
    fb,vb = [channel(d['z'],decoder(fit['z']),task)[:,0] for d in (fit,val)]
    sd = np.maximum(1e-8,fit['x'].std(0))
    rows = []
    cost = np.array([0.,.05,.05])
    for i,x in enumerate(val['x']):
        pool = np.flatnonzero(fit['first']==val['first'][i])
        near = sorted(pool,key=lambda k:np.sum(((x-fit['x'][k])/sd)**2))[:4]
        p = ft[near].mean(0)
        blind = best(p.mean(0))
        direct_known = best(p[:,0])
        joint = np.einsum('iwaz,iwas->azs',fb[near],ft[near])/8
        informed = best(joint)
        denied = best(p.mean(0).max(-1)-cost)
        allowed = best(joint.max(-1).sum(-1)-cost)
        selected = -cost.copy()
        for w in range(2):
            for z in range(2):
                for a in range(3):
                    selected[a] += .5*vb[i,w,a,z]*vt[i,w,a,informed[a,z]]
        truth = vt[i,np.arange(2),0,direct_known].mean()
        denied_score = vt[i,:,denied,blind[denied]].mean()-cost[denied]
        rows.append([*selected,selected[allowed],denied_score,truth])
    direct,plus,minus,policy,denied,known = np.array(rows).T
    for name,value in [('net',policy),('access',policy-denied)]:
        np.testing.assert_allclose(se(value),expected['stats']['local_'+name],atol=1e-14)
    return {k:se(x) for k,x in dict(direct=direct,known=known,gain=known-direct,
            plus=plus,minus=minus,vs_direct=policy-direct,vs_plus=policy-plus,vs_minus=policy-minus).items()}


if __name__=='__main__':
    root = Path(sys.argv[1])
    summary = json.loads((root/'calibration.json').read_text())
    report = {}
    for task,grids in summary.items():
        report[task] = {}
        for grid,row in grids.items():
            dense = grid=='fine'
            fit,val = [walk(root,t,dense) if task=='walk' else push(t,dense) for t in (True,False)]
            r = check(task,fit,val,row)
            report[task][grid] = r
            print(task,grid,{k:round(v[0]*100,2) for k,v in r.items()})
    (root/'calibration_check.json').write_text(json.dumps(report,indent=2)+'\n')
