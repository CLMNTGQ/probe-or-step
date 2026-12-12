"""Frozen-feature probes on separate starts. No decoding regression drives control."""
import json
from pathlib import Path
import sys
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.metrics import adjusted_rand_score
import torch

from network import FIT, SEEDS, bank, predict_bank
from controller import ContactWorld


def effective_rank(z):
    x = z.reshape(-1,z.shape[-1]).astype(float)
    s = np.linalg.svd(x-x.mean(0),compute_uv=False)
    p = s**2 / max(1e-12,(s**2).sum())
    return float(np.exp(-(p*np.log(p.clip(1e-12))).sum()))


def probe(world,calib,test):
    xc,yc = calib
    x,y = test
    net = world.net
    pred = predict_bank(net,x).numpy()
    target = net.targets(y).numpy()
    pcal = predict_bank(net,xc).numpy()
    true = y.numpy()
    mu, sigma = net.ym.numpy(), net.ys.numpy()
    normalized = (yc.numpy()-mu)/sigma
    pred_raw = np.empty_like(true)
    for t in range(3):
        model = Ridge(alpha=1.).fit(pcal[...,t,:].reshape(-1,net.width),
                                     normalized[...,t,:].reshape(-1,4))
        pred_raw[...,t,:] = model.predict(pred[...,t,:].reshape(-1,net.width)).reshape(-1,4,10,4)
    def err_mm(estimate):
        err = np.linalg.norm((estimate-true)[...,:2],axis=-1)*1000
        return err.reshape(-1,4,4,10,3).mean((1,2,3))
    def mse(values):
        return ((values-target)**2).mean((0,1,2,4)).tolist()
    # Within each reset, exchange the packet with another support at the same gesture.
    displaced = np.roll(pred.reshape(-1,4,4,10,3,net.width),1,axis=1).reshape(pred.shape)
    signals = [world.models[g,1].predict(x[:,g].numpy()) for g in range(4)]
    reference = np.tile(np.arange(4),len(x)//4)
    results = dict(mse=mse(pred),wrong_action=mse(np.roll(pred,1,axis=2)),wrong_contact=mse(displaced),
                   target_rank=effective_rank(target),pred_rank=effective_rank(pred),
                   target_std=float(target.reshape(-1,net.width).std(0).mean()),
                   pred_std=float(pred.reshape(-1,net.width).std(0).mean()),
                   signal_ari=[float(adjusted_rand_score(reference,s)) for s in signals])
    if net.mode=='direct':
        results['unread_direct_mm'] = err_mm(mu+sigma*pred).mean(0).tolist()
    return results,err_mm(mu+sigma*pred_raw),err_mm(mu)


def paired(x):
    rng = np.random.default_rng(5150)
    indices = rng.integers(len(x),size=(5000,len(x)))
    return dict(mean=x.mean(0).tolist(),ci=np.quantile(x[indices].mean(1),[.025,.975],axis=0).T.tolist())


if __name__ == '__main__':
    dev,held,weights,out = map(Path,sys.argv[1:])
    x,y,_ = bank(dev,20000,24)
    test = bank(held,22000,64)[:2]
    summary = {}
    errors = {}
    for mode in ('jepa','direct'):
        runs = []
        for seed in SEEDS:
            key = mode+str(seed)
            world = ContactWorld(weights/(key+'.pt'))
            diag,err,baseline = probe(world,(x[FIT:],y[FIT:]),test)
            diag['mm'] = err.mean(0).tolist()
            summary[key] = diag
            runs.append(err)
        errors[mode] = np.mean(runs,axis=0)
    errors['mean_only'] = baseline
    errors['jepa_minus_direct'] = errors['jepa']-errors['direct']
    errors['jepa_minus_mean'] = errors['jepa']-baseline
    report = dict(details=summary,errors={k:paired(v) for k,v in errors.items()})
    (out/'diagnostics.json').write_text(json.dumps(report,indent=2,allow_nan=False))
    print(report['errors'],summary['jepa11'])
