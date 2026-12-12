"""Paired JEPA prediction controls on later blocks with the same target encoder."""
import json
from pathlib import Path
import sys
import torch
from adapt import dataset
from continuous import Continuous, SEEDS
from stream_run import attach
from evaluate import ci


@torch.no_grad()
def checks(weights,out):
    x,g,a,y = dataset(out/'stream-held.npz')
    _,gt,at,yt = dataset(out/'stream-fit.npz')
    idx = torch.arange(len(x))
    perm = idx.clone()
    # Supply a different packet from the same first-gesture family and duration.
    for j in range(4):
        rows = idx[g==j]
        perm[rows] = rows.roll(len(rows)//2)
    assert (g[perm]==g).all() and (idx//15!=perm//15).all()
    scores = {}
    for seed in SEEDS:
        model = Continuous(weights,seed)
        net = attach(model,weights/f'adapter{seed}.pt').net
        t = net.teacher((y-net.ym[g,a])/net.ys[g,a])
        train_targets = net.teacher((yt-net.ym[gt,at])/net.ys[gt,at])
        mean = torch.stack([train_targets[(gt==j)&(at==k)].mean(0) for j in range(4)
                            for k in range(10)]).reshape(4,10,3,-1)
        p = net(x,g)
        for key,z in dict(adapted=p[idx,a],mismatched_contact=p[perm,a],
                          mismatched_action=p[idx,(a+1)%10],mean=mean[g,a]).items():
            err = (z-t).square().mean((1,2)).reshape(24,15).mean(1)
            scores.setdefault(key,[]).append(err)
    per = {k:torch.stack(v).mean(0).numpy().astype(float) for k,v in scores.items()}
    for k in ('mean','mismatched_action','mismatched_contact'):
        per['adapted_minus_'+k] = per['adapted']-per[k]
    return {k:ci(x) for k,x in per.items()}


if __name__ == '__main__':
    weights,out = map(Path,sys.argv[1:])
    result = checks(weights,out)
    (out/'stream-checks.json').write_text(json.dumps(result,indent=2,allow_nan=False))
    print(result)
