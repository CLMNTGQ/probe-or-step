"""Continuous, paired evaluation with a common support schedule."""
import json
import sys
from pathlib import Path

from route import Bench, World, mission
from latent import Latent


def policies(mode, fit, weights):
    if mode == 'references':
        yield 'linear', Latent(fit, 11), ('full',)
        yield 'labelled', World(fit), ('full',)
        return
    from controller import ContactWorld
    if mode == 'original':
        yield 'original', ContactWorld(weights/'jepa11.pt'), ('full','blind')
        return
    if mode == 'sensitivity':
        for seed in (29,47):
            yield f'smooth{seed}', ContactWorld(weights/f'jepa{seed}.pt', smooth=True), ('full','blind')
        return
    if mode == 'smooth':
        yield 'smooth', ContactWorld(weights/'jepa11.pt', smooth=True), ('full','blind')
        return
    for seed in (11,29,47):
        key = mode+str(seed)
        yield key, ContactWorld(weights/(key+'.pt')), ('full','blind') if mode=='jepa' else ('full',)


if __name__ == '__main__':
    _, mode, fit, weights, rl, walk, out, shard, count = sys.argv
    assert mode in ('references','jepa','direct','original','smooth','fixed','sensitivity')
    bench = Bench(Path(rl).resolve(), Path(walk))
    friction = bench.m.geom_friction[bench.floor].copy()
    for name,model,arms in policies(mode,Path(fit),Path(weights)):
        for i in range(int(shard),24,int(count)):
            seed = (31000 if mode=='original' else 32000)+i
            for arm in arms:
                path = Path(out)/f'{seed}-{name}-{arm}.json'
                rows = mission(bench,model,seed,arm,friction,schedule_seed=31000+i)
                path.write_text(json.dumps(rows,allow_nan=False))
