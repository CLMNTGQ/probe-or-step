"""JEPA context adaptation on executed actions, without support labels."""
from pathlib import Path
from copy import deepcopy
import sys
import json
import numpy as np
import torch
from network import ContactPredictor, SEEDS
from evaluate import ci


def archive(src,out):
    for name,start,n in [('fit',34000,64),('held',35000,24)]:
        rows = []
        for i in range(start,start+n):
            with np.load(src/f'{i}.npz') as raw:
                rows.append(dict(raw))
        np.savez_compressed(out/f'stream-{name}.npz',**{k:np.stack([r[k] for r in rows]) for k in rows[0]})


def dataset(path):
    with np.load(path) as raw:
        x = torch.tensor(raw['packets'][:,1:],dtype=torch.float32).reshape(-1,35)
        y = torch.tensor(raw['targets'][:,1:],dtype=torch.float32).reshape(-1,3,4)
        g,a = torch.tensor(raw['actions'][:,1:],dtype=torch.long).reshape(-1,2).T
    return x,g,a,y


def freeze(path):
    net = ContactPredictor('jepa')
    net.load_state_dict(torch.load(path,weights_only=True,map_location='cpu')['network'])
    return net.requires_grad_(False).eval()


def loss(net,data):
    x,g,a,y = data
    with torch.no_grad():
        z = net.teacher((y-net.ym[g,a])/net.ys[g,a])
    pred = net(x,g)[torch.arange(len(x)),a]
    return (pred-z).square().mean((1,2))


def fit(path,data,seed):
    original = freeze(path)
    normalized = deepcopy(original)
    x,g,a,y = data
    for gesture in range(4):
        normalized.xm[gesture] = x[g==gesture].mean(0)
        normalized.xs[gesture] = x[g==gesture].std(0).clamp_min(1e-5)
    net = deepcopy(normalized)
    net.sensor.requires_grad_(True)
    net.context.requires_grad_(True)
    params = [p for p in net.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params,lr=.001)
    rng = torch.Generator().manual_seed(seed)
    for _ in range(40):
        for ids in torch.randperm(len(x),generator=rng).split(64):
            opt.zero_grad(set_to_none=True)
            loss(net,tuple(v[ids] for v in data)).mean().backward()
            torch.nn.utils.clip_grad_norm_(params,5.)
            opt.step()
    net.requires_grad_(False)
    for k,v in original.state_dict().items():
        if not k.startswith(('sensor.','context.','xm','xs')):
            torch.testing.assert_close(v,net.state_dict()[k],rtol=0,atol=0)
    return dict(original=original,normalized=normalized,adapted=net)


def evaluate(weights,out):
    training = dataset(out/'stream-fit.npz')
    held = dataset(out/'stream-held.npz')
    errors = {k:[] for k in ('original','normalized','adapted')}
    for seed in SEEDS:
        models = fit(weights/f'jepa{seed}.pt',training,seed)
        for k,m in models.items():
            errors[k].append(loss(m,held).numpy().reshape(24,15).mean(-1))
        state = {k:v for k,v in models['adapted'].state_dict().items()
                 if k.startswith(('sensor.','context.','xm','xs'))}
        torch.save(state,weights/f'adapter{seed}.pt')
    means = {k:np.mean(v,0).astype(float) for k,v in errors.items()}
    for key in ('original','normalized'):
        means['adapted_minus_'+key] = means['adapted']-means[key]
    return dict(mse={k:ci(v) for k,v in means.items()},
                fit_means={k:np.mean(v,axis=1).tolist() for k,v in errors.items()},
                falls={k:int((np.load(out/f'stream-{k}.npz')['up'].min(1)<.5).sum()) for k in ('fit','held')})


if __name__ == '__main__':
    src,weights,out = map(Path,sys.argv[1:])
    if str(src)!='saved':
        archive(src,out)
    result = evaluate(weights,out)
    print(result)
    (out/'adapt.json').write_text(json.dumps(result,indent=2))
