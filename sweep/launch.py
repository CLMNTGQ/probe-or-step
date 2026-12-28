"""Conditional swaps of frozen corrections in the historical 60 + 20 archive."""
import argparse
from pathlib import Path

import numpy as np

from channels import N, shuffle
from common import ARMS, FEES, FIT, LOADS, RADII, ROOT, bank, save
from decision import decoder, apply
from opportunity import successful

AXES = ('launch', 'floor')
TICKS = np.array([40, 50, 60])


def paired(y, x, hit, bit, action):
    """Two starts of the same family per pair. Exchange only the suffix choice."""
    n = len(y)
    if (y.ndim != 4 or y.shape[1] != 2 or y.dtype.kind != 'b' or
            x.shape != (n,2,60) or hit.shape != (n,2) or bit.shape != (n,2) or
            action.shape != y.shape[:-1] or not np.isfinite(x).all() or
            (action<0).any() or (action>=y.shape[-1]).any()):
        raise ValueError('Invalid paired arrays')
    a, b = y[:,0], y[:,1]
    conflict = a.any(-1) & b.any(-1) & ~(a & b).any(-1)
    ticks = (x[:,0]!=x[:,1]).reshape(n,3,20).any(-1)
    first = np.where(ticks,TICKS,81).min(-1)
    early = first < hit.min(-1)
    won = np.take_along_axis(y,action[...,None],axis=-1)[...,0]
    swap = np.take_along_axis(y,action[:,::-1,...,None],axis=-1)[...,0]
    different = bit[:,0]!=bit[:,1]
    changed = action[:,0]!=action[:,1]
    if (different & (first==81)).any() or (changed & ~different[:,None]).any():
        raise ValueError('Inconsistent packet, bit or action')
    counts = dict(conflict=conflict.sum(0),precontact=conflict[early].sum(0),
                  bit=conflict[different].sum(0),action=(conflict & changed).sum(0),
                  both=(conflict & won.all(1)).sum(0),
                  helped=(won & ~swap).sum((0,1)),hurt=(~won & swap).sum((0,1)))
    for t in (40,50,60,81):
        counts['first'+str(t) if t!=81 else 'identical'] = conflict[first==t].sum(0)
    # Twice the expected success count over all pairwise permutations.
    counts['null_x2'] = won.sum((0,1)) + swap.sum((0,1))
    np.testing.assert_array_equal(2*won.sum((0,1))-counts['null_x2'],counts['helped']-counts['hurt'])
    return counts, early.sum()


def pair_capacity(y, table, bit):
    """The frozen bit can choose only between its two saved actions for each query."""
    a,b = y[:,0],y[:,1]
    conflict = a.any(-1) & b.any(-1) & ~(a & b).any(-1)
    left,right = [np.take_along_axis(y,row[None,None,:,None],axis=-1)[...,0] for row in table]
    cover = conflict & (left | right).all(1)
    return dict(coverable=cover.sum(0),distinct_coverable=cover[bit[:,0]!=bit[:,1]].sum(0))


def order(x, axis):
    # Stored axes: 16 families, two launches, two floors, remaining fields.
    if axis=='launch':
        x = x.swapaxes(1,2)
    elif axis!='floor':
        raise ValueError('Unknown axis')
    return x.reshape(-1,2,*x.shape[3:])


def replay(raw, saved):
    success = successful(raw['fork_xy'],raw['fork_up'])
    fields, evidence = {}, []
    for s,(l,k) in enumerate(np.ndindex(3,12)):
        sensors = raw['bit_input'][:,l][:,:,[0,k]].astype(float)
        # Reconstruct the historical bit, never change the archived choices.
        bits = apply(sensors[FIT:],decoder(sensors[:FIT]))
        for j,arm in enumerate(ARMS):
            table = saved['choices'][s,:,j].reshape(2,20)
            for block in (0,1):
                ix = slice(16*block,16*block+16)
                x = sensors[FIT:][ix,:,:,j]
                bit = bits[ix,:,:,j]
                action = table[bit.astype(int)]
                hit = raw['hit'][FIT:][ix,l][:,:,[0,k],arm]
                y = success[FIT:][ix,l][:,:,[0,k],j].reshape(16,2,2,20,8)
                actual = np.take_along_axis(y,action[...,None],axis=-1)[...,0].sum((0,1,2))
                values = dict(active=actual,shuffle_x64=shuffle(y.reshape(N,20,8),action.reshape(N,20)))
                for name in ('active','masked','fixed'):
                    v = saved[name][s,ix]
                    if name!='fixed':
                        v = v[:,j]
                    wins = (4*v.reshape(16,20).sum(0)).astype(int)
                    if name=='active':
                        np.testing.assert_array_equal(wins,actual)
                    values[name] = wins
                for axis in AXES:
                    counts,early = paired(*(order(z,axis) for z in (y,x,hit,bit,action)))
                    counts.update(pair_capacity(order(y,axis),table,order(bit,axis)))
                    assert (counts['both']<=counts['distinct_coverable']).all()
                    if axis=='floor':
                        assert not early
                        if k==0:
                            assert not counts['conflict'].any()
                            np.testing.assert_array_equal(counts['null_x2'],2*actual)
                    values[axis+'_x2'] = counts['null_x2']
                    for q in range(20):
                        key = dict(prefix=arm,axis=axis,block=320+16*block,load_g=LOADS[l],
                                   tile=k,goal=q//4,radius_mm=RADII[q%4])
                        evidence.append(dict(**key,**{name:arr[q] for name,arr in counts.items()}))
                for name,arr in values.items():
                    if name not in fields:
                        fields[name]=np.zeros((2,2,36,5,4),int)
                    fields[name][j,block,s] = arr.reshape(5,4)
    return fields,evidence


def thresholds(a, free, selected, fee, n):
    # All inputs except the selected mask are integer win counts times 64.
    live = a['active']
    wins = lambda x, y: (100*(x-y)>fee*n*N).all(0)
    access = {name:wins(live,v) for name,v in a.items() if name!='active'}
    result = {'access_'+k:v for k,v in access.items()}
    for axis in AXES:
        result['access_controls_'+axis] = access[axis] & access['mask'] & access['shuffle']
    result['access_all'] = np.logical_and.reduce(list(access.values()))
    if free is not None:
        result['arc_wins'] = wins(live,free)
        for axis in AXES:
            null = a[axis]
            result['null_wins_'+axis] = wins(null,free)
            result['survives_'+axis] = result['arc_wins'] & wins(null,free)
            result['decisive_'+axis] = result['arc_wins'] & (100*(null-free)<=fee*n*N).all(0)
            result['selected_decisive_'+axis] = selected & result['decisive_'+axis]
        result['selected_wins'] = selected & result['arc_wins']
    return {k:int(v.sum()) for k,v in result.items()}


def summaries(f, records, pred):
    counts, fees = [], []
    for j,arm in enumerate(ARMS):
        for goal in ['all',*range(5),'mean']:
            def pick(v):
                if goal=='all':
                    return v
                if goal=='mean':
                    return v.sum(-2)
                return v[...,goal,:]
            v = {k: pick(x[j]) for k,x in f.items()}
            a = dict(active=N*v['active'],mask=N*v['masked'],shuffle=v['shuffle_x64'],
                     **{axis:N//2*v[axis+'_x2'] for axis in AXES})
            n = N*(5 if goal=='mean' else 1)
            key = dict(prefix=arm,goal=goal,queries=a['active'][0].size)
            if goal!='mean':
                for axis in AXES:
                    for b in (0,1,'both'):
                        rows = [r for r in records if r['prefix']==arm and r['axis']==axis
                                and (goal=='all' or goal==r['goal'])
                                and (b=='both' or 320+16*b==r['block'])]
                        r = {k:sum(row[k] for row in rows) for k in rows[0]
                             if k not in ('prefix','axis','block','load_g','tile','goal','radius_mm','null_x2')}
                        gain = 100*(r['helped']-r['hurt'])/(2*N*len(rows))
                        counts.append(dict(**key,axis=axis,block='both' if b=='both' else 320+b*16,
                                           pairs=len(rows)*N//2,**r,gain_pts=gain))
            free = N*np.maximum(v['fixed'],pick(f['active'][0])) if j==1 else None
            for fee in (round(100*p) for p in FEES):
                selected = 100*pick(pred[:,1]-pred[:,0])>fee*n/N
                stats = thresholds(a,free,selected,fee,n)
                fees.append(dict(**key,fee_pts=fee,**stats))
    for row in fees:
        for name in fees[-1]:
            row.setdefault(name,None)
    return counts,fees


def run(folder):
    folder.mkdir(exist_ok=True,parents=True)
    with np.load(ROOT/'results/decisions.npz',allow_pickle=False) as saved:
        fields, records = replay(bank(ROOT/'bank'),saved)
        counts, fees = summaries(fields,records,saved['pred'])
    save(folder/'summary.csv',counts)
    save(folder/'prices.csv',fees)
    for arm in ARMS:
        save(folder/f'cases_{arm}.csv',(r for r in records if r['prefix']==arm))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('out',type=Path)
    run(arg.parse_args().out)
