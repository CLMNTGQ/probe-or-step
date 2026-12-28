"""Finite-table ceilings for a shared suffix menu. Never export hindsight actions."""
import argparse
from pathlib import Path

import numpy as np

from common import ARMS, FIT, LOADS, RADII, ROOT, bank, save
from opportunity import successful


def bounds(y, saved):
    # Axes are family, launch, floor, suffix. The first and second halves are blocks.
    if y.dtype!=np.bool_ or y.shape[1:]!=(2,2,8) or len(y)%2 or not len(y):
        raise ValueError('Expected two equal family blocks')
    if len(saved)!=2 or not all(0<=a<8 for a in saved):
        raise ValueError('Unexpected frozen actions')
    bits = np.array([1<<a for a in range(8)])
    sets = y @ bits
    masks = np.arange(1,256)
    sizes = np.array([int(m).bit_count() for m in masks])
    index = (1<<int(saved[0]) | 1<<int(saved[1]))-1
    wins = (sets[...,None] & masks)!=0
    fields={}
    for axis,dim in [('launch',1),('floor',2)]:
        a,b = np.moveaxis(sets,dim,0)
        conflict = (a!=0) & (b!=0) & ((a&b)==0)
        cover = wins.all(axis=dim)[conflict].sum(0)
        assert cover[-1]==conflict.sum()
        fields[axis] = cover
    score = wins.reshape(2,-1,len(masks)).sum(1)
    blind = score[:,sizes==1].max(1)
    fields['gain'] = (score-blind[:,None]).min(0)
    out={}
    for name,value in fields.items():
        out[name+'_frozen'] = int(value[index])
        for k in range(1,9):
            out[name+'_'+str(k)] = int(value[sizes==k].max())
        assert out[name+'_frozen']<=out[name+'_2']
    return out


def evaluate(raw,choices):
    success = successful(raw['fork_xy'][FIT:],raw['fork_up'][FIT:])
    for s,(l,k) in enumerate(np.ndindex(3,12)):
        for j,arm in enumerate(ARMS):
            y = success[:,l][:,:,[0,k],j].reshape(32,2,2,20,8)
            table = choices[s,:,j].reshape(2,20)
            for q in range(20):
                yield dict(prefix=arm,load_g=LOADS[l],tile=k,goal=q//4,radius_mm=RADII[q%4],
                           **bounds(y[:,:,:,q],table[:,q]))


def report(rows):
    for arm in ARMS:
        group = [r for r in rows if r['prefix']==arm]
        assert len(group)==720
        for capacity in ['frozen',*map(str,range(1,9))]:
            key = dict(prefix=arm,capacity=capacity)
            for axis in ['launch','floor']:
                col = axis+'_'+capacity
                key[axis+'_covered'] = sum(r[col] for r in group)
                key[axis+'_all'] = sum(r[col]==r[axis+'_8']>0 for r in group)
            for fee in (0,1,5,10):
                key['above_'+str(fee)] = sum(100*r['gain_'+capacity]>64*fee for r in group)
            yield key


def run(folder):
    if not __debug__:
        raise RuntimeError('Assertions required')
    folder.mkdir(exist_ok=True,parents=True)
    with np.load(ROOT/'results/decisions.npz',allow_pickle=False) as saved:
        records = list(evaluate(bank(ROOT/'bank'),saved['choices']))
    save(folder/'queries.csv',records)
    save(folder/'summary.csv',report(records))


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out',type=Path)
    run(cli.parse_args().out)
