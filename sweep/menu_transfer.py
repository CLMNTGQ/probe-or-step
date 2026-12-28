"""Transfer of perfect-information coverage from original fitting families. No policy export."""
import argparse
from pathlib import Path

import numpy as np

from common import ARMS, FIT, LOADS, RADII, ROOT, bank, save
from opportunity import successful

MASKS = np.arange(1,256)
SIZES = np.array([int(m).bit_count() for m in MASKS])
BITS = 1 << np.arange(8)


def subsets(y):
    if y.shape!=(FIT,2,2,8) or y.dtype!=np.bool_:
        raise ValueError('Expected only the fitting block')
    counts = (((y@BITS)[...,None]&MASKS)!=0).sum((0,1,2))
    return [np.flatnonzero((SIZES==k)&(counts==counts[SIZES==k].max())) for k in range(1,9)]


def score(y, retained, frozen):
    if y.shape!=(32,2,2,8) or y.dtype!=np.bool_:
        raise ValueError('Unexpected evaluation grid')
    sets = y@BITS
    win = (sets[...,None]&MASKS)!=0
    totals = win.reshape(2,64,-1).sum(1)
    gain = (totals-totals[:,SIZES==1].max(1)[:,None]).min(0)
    coverage = {}
    for axis,dim in [('launch',1),('floor',2)]:
        a,b = np.moveaxis(sets,dim,0)
        conflict = (a!=0)&(b!=0)&((a&b)==0)
        coverage[axis] = win.all(dim)[conflict].sum(0)
    for k,idx in enumerate(retained,1):
        field = dict(size=k,ties=len(idx),minimum=gain[idx].min(),sum_gain=gain[idx].sum(),
                     maximum=gain[idx].max(),hindsight=gain[SIZES==k].max(),
                     frozen=gain[(int(BITS[frozen[0]])|int(BITS[frozen[1]]))-1])
        for name,c in coverage.items():
            field[name+'_min'] = c[idx].min()
            field[name+'_sum'] = c[idx].sum()
            field[name+'_max'] = c[idx].max()
        yield field


def cells(raw,choices):
    success=successful(raw['fork_xy'],raw['fork_up'])
    for s,(l,k) in enumerate(np.ndindex(3,12)):
        for j,arm in enumerate(ARMS):
            y=success[:,l][:,:,[0,k],j].reshape(48,2,2,20,8)
            table=choices[s,:,j].reshape(2,20)
            for q in range(20):
                menus=subsets(y[:FIT,:,:,q])
                for data in score(y[FIT:,:,:,q],menus,table[:,q]):
                    yield dict(prefix=arm,load_g=LOADS[l],tile=k,goal=q//4,radius_mm=RADII[q%4],**data)


def summarize(rows):
    for arm in ARMS:
        for size in range(1,9):
            group=[r for r in rows if r['prefix']==arm and r['size']==size]
            if len(group)!=720:
                raise ValueError('Incomplete table')
            for fee in (0,1,5,10):
                out=dict(prefix=arm,size=size,fee_pts=fee,tied=sum(r['ties']>1 for r in group))
                for field in ('minimum','maximum','hindsight','frozen'):
                    out[field]=sum(100*r[field]>fee*64 for r in group)
                out['mean']=sum(100*r['sum_gain']>fee*64*r['ties'] for r in group)
                for name in ('launch','floor'):
                    out[name+'_min']=sum(r[name+'_min'] for r in group)
                    out[name+'_mean']=sum(r[name+'_sum']/r['ties'] for r in group)
                    out[name+'_max']=sum(r[name+'_max'] for r in group)
                yield out


def run(folder):
    folder.mkdir(exist_ok=True,parents=True)
    with np.load(ROOT/'results/decisions.npz',allow_pickle=False) as saved:
        records=list(cells(bank(ROOT/'bank'),saved['choices']))
    save(folder/'summary.csv',summarize(records))
    for arm in ARMS:
        save(folder/f'queries_{arm}.csv',(r for r in records if r['prefix']==arm))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out',type=Path)
    run(cli.parse_args().out)
