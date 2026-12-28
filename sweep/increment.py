"""Incremental access to archived readings under a fixed first movement and lookup."""
import argparse
from math import lcm
from pathlib import Path

import numpy as np

from channels import N, partition, shuffle
from common import ARMS, FEES, FIT, LOADS, RADII, ROOT, bank, save
from decision import decoder, apply
from opportunity import successful

TRANSITIONS = ((40,60),(40,50),(50,60))


def reveal(x, center, weight, tick):
    """The sensor intervention has no query labels, outcomes or fitting access."""
    if tick not in (40,50,60) or x.ndim!=2 or x.shape[1]!=60:
        raise ValueError('Unexpected packet or tick')
    end = 2*(tick-30)
    given = np.broadcast_to(center,x.shape).copy()
    given[:,:end] = x[:,:end]
    if not np.isfinite(given).all():
        raise ValueError('Missing reading')
    return apply(given,(center,weight))


def classes(x,tick):
    return np.unique(x[:,:2*(tick-30)],axis=0,return_inverse=True)[1]


def grouped_shuffle(y,action,labels):
    """Expected wins over permutations within equal early histories, as fractions."""
    _,group,n = np.unique(labels,return_inverse=True,return_counts=True)
    scale = lcm(*map(int,n))
    numer = np.zeros(y.shape[1],dtype=np.int64)
    for i,size in enumerate(n):
        ix = group==i
        numer += (scale//int(size))*shuffle(y[ix],action[ix])
    return numer,scale


def compare(x, y, table, center, weight, pair):
    if (len(x)!=N or y.shape!=(N,20,8) or table.shape!=(2,20) or
            not np.isfinite(x).all() or pair not in TRANSITIONS):
        raise ValueError('Unexpected archived block')
    y2 = np.stack(
        [y[:,np.arange(20),row] for row in table],axis=2)
    a,b = pair
    g,h = classes(x,a), classes(x,b)
    early, late = [reveal(x,center,weight,t).astype(int) for t in (a,b)]
    before, after = [y2[np.arange(N),:,v] for v in (early,late)]
    bit = np.broadcast_to(late[:,None],after.shape)
    numer,denom = grouped_shuffle(y2,bit,g)
    gains = (after & ~before).sum(0)
    losses = (before & ~after).sum(0)
    split = np.array([len(np.unique(h[g==i]))>1 for i in np.unique(g)])
    switches = table[early]!=table[late]
    counts = dict(early=before.sum(0),late=after.sum(0),changed=switches.sum(0),
                  gains=gains,losses=losses,conditional_num=numer,
                  shuffle_x64=shuffle(y2,bit),oracle_early=partition(y2,g),oracle_late=partition(y2,h))
    packet = dict(classes=len(split),split=int(split.sum()),split_states=int(split[g].sum()),
                  flipped=int((early!=late).sum()),denominator=denom)
    assert np.all(counts['late']-counts['early']==gains-losses)
    assert np.all(gains+losses<=counts['changed'])
    assert np.all(counts['early']<=counts['oracle_early'])
    assert np.all(counts['late']<=counts['oracle_late'])
    assert np.all(counts['oracle_late']>=counts['oracle_early'])
    if not split.any():
        np.testing.assert_array_equal(numer,denom*counts['late'])
    return counts,packet


def replay(raw,saved):
    y = successful(raw['fork_xy'][FIT:],raw['fork_up'][FIT:])
    rows,packets = [],[]
    for s,(l,k) in enumerate(np.ndindex(3,12)):
        sensors = raw['bit_input'][:,l][:,:,[0,k]].astype(float)
        centers,weights = decoder(sensors[:FIT])
        for block in (0,1):
            ix = slice(16*block,16*block+16)
            def archived(field,j=None):
                values = saved[field][s,ix]
                if j is not None:
                    values=values[:,j]
                return (4*values.reshape(16,20).sum(0)).astype(int)
            forward,fixed = archived('active',0),archived('fixed')
            for j,arm in enumerate(ARMS):
                x = sensors[FIT:][ix,:,:,j].reshape(N,60)
                table = saved['choices'][s,:,j].reshape(2,20)
                wins = y[ix,l][:,:,[0,k],j].reshape(N,20,8)
                for pair in TRANSITIONS:
                    values,packet = compare(x,wins,table,centers[j],weights[j],pair)
                    key = dict(prefix=arm,block=320+16*block,load_g=LOADS[l],tile=k,
                               from_ms=pair[0]*20,to_ms=pair[1]*20)
                    if pair[1]==60:
                        np.testing.assert_array_equal(values['late'],archived('active',j))
                    if k==0:
                        assert not packet['flipped'] and not packet['split']
                    values.update(masked=archived('masked',j),forward=forward,fixed=fixed)
                    packets.append(dict(**key,**packet))
                    for q in range(20):
                        rows.append(dict(**key,goal=q//4,radius_mm=RADII[q%4],
                                         **{n:int(v[q]) for n,v in values.items()},
                                         denominator=packet['denominator']))
    return rows,packets


def summarize(rows,pred):
    for arm in ARMS:
        for a,b in TRANSITIONS:
            records = [r for r in rows if (r['prefix'],r['from_ms'],r['to_ms'])==(arm,20*a,20*b)]
            # Canonical row order is setting, block, goal, radius.
            scale = lcm(N,*(r['denominator'] for r in records))
            def wins(key):
                def to_units(r):
                    d = {'shuffle_x64':N,'conditional_num':r['denominator']}.get(key,1)
                    return r[key]*(scale//d)
                return np.array([to_units(r) for r in records]).reshape(36,2,5,4).swapaxes(0,1)
            totals = {k:wins(k) for k in ('early','late','conditional_num','shuffle_x64',
                                          'masked','forward','fixed','oracle_early','oracle_late')}
            for goal in ['all',*range(5),'mean']:
                def select(v):
                    if goal=='all':
                        return v
                    return v.sum(-2) if goal=='mean' else v[...,goal,:]
                score = {k:select(v) for k,v in totals.items()}
                score['free'] = np.maximum(score['forward'],score['fixed'])
                m = 5 if goal=='mean' else 1
                for fee in (round(100*p) for p in FEES):
                    def beats(left,right):
                        return (100*(score[left]-score[right]) > fee*N*scale*m).all(0)
                    before,cond,mask,whole = [beats('late',k) for k in
                                              ('early','conditional_num','masked','shuffle_x64')]
                    price = dict(prefix=arm,from_ms=20*a,to_ms=20*b,goal=goal,fee_pts=fee,
                                 queries=before.size,earlier=before.sum(),conditional=cond.sum(),
                                 oracle=beats('oracle_late','oracle_early').sum(),
                                 incremental=(before & cond).sum(),all_controls=(before & cond & mask & whole).sum())
                    motion = dict.fromkeys(('wins','survive','reversed','selected_reversed'))
                    if arm==2 and b==60:
                        win = beats('late','free')
                        lose = (100*(score['early']-score['free'])<=fee*N*scale*m).all(0)
                        selected = 100*select(pred[:,1]-pred[:,0])>fee*m
                        motion.update(wins=win.sum(),survive=(win & beats('early','free')).sum(),
                                      reversed=(win & lose).sum(),selected_reversed=(win & lose & selected).sum())
                    yield dict(**price,**motion)


def run(out):
    if not __debug__:
        raise RuntimeError('Assertions required')
    out.mkdir(exist_ok=True,parents=True)
    with np.load(ROOT/'results/decisions.npz',allow_pickle=False) as saved:
        records,packets = replay(bank(ROOT/'bank'),saved)
        save(out/'prices.csv',summarize(records,saved['pred']))
    save(out/'packets.csv',packets)
    for a,b in TRANSITIONS:
        save(out/f'cases_{a}_{b}.csv',(r for r in records if r['from_ms']==20*a and r['to_ms']==20*b))


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('out',type=Path)
    run(cli.parse_args().out)
