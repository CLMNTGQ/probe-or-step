"""Fixed-motion information partitions and original policy replay. Evaluator only."""
import argparse
from pathlib import Path

import numpy as np

from common import ARMS, FEES, FIT, LOADS, RADII, ROOT, bank, save
from opportunity import successful

N = 64  # two launches and two floor slots in each of 16 families per block
ORACLES = ('blind', 'family', 'launch', 'floor', 'both', 'bit', 'packet')
MATCHED = ('disjoint', 'different_packet', 'different_bit', 'different_action', 'win_both')


def partition(y, label):
    """Retrospective optimal wins given an observed label. y is state x query x suffix."""
    label = np.asarray(label)
    if (y.ndim != 3 or y.shape[0] != len(label) or y.dtype.kind != 'b'
            or label.ndim != 1 or not np.isfinite(label).all()):
        raise ValueError('Expected finite state labels and binary outcomes')
    _, codes = np.unique(label, return_inverse=True)
    total = np.zeros((codes.max()+1, *y.shape[1:]), dtype=np.int64)
    np.add.at(total, codes, y)
    return total.max(-1).sum(0)


def matched(y, packet, bit, action, won):
    """Which disjoint successes are distinguished and then both attained?"""
    a, b = y[::2], y[1::2]
    distinct = lambda x: x[::2] != x[1::2]
    d = a.any(-1) & b.any(-1) & ~(a & b).any(-1)
    result = [d, d & distinct(packet)[:, None], d & distinct(bit)[:, None],
              d & distinct(action), d & won[::2] & won[1::2]]
    assert all(not (q & ~p).any() for p, q in zip(result, result[1:]))
    return dict(zip(MATCHED, [m.sum(0) for m in result], strict=True))


def shuffle(y, action):
    """Expected wins times number of states, under uniform label permutations."""
    return sum((action == a).sum(0) * y[:, :, a].sum(0) for a in range(y.shape[-1]))


def score(y, x, bit, table, mask):
    """Independent hidden states are never assumed. Order family, launch, floor."""
    if y.shape != (N, 20, 8) or x.shape != (N, 60) or bit.shape != (N,):
        raise ValueError('Incomplete block')
    if not np.isfinite(x).all():
        raise ValueError('Nonfinite packet')
    idx = np.arange(N)
    launch = idx // 2
    packet = np.unique(x, axis=0, return_inverse=True)[1]
    labels = (idx*0, idx//4, launch, idx%2, idx, bit, packet)
    scores = {k: partition(y, key) for k, key in zip(ORACLES, labels, strict=True)}
    for parent, child in [('blind','family'),('family','launch'),('blind','floor'),
                          ('blind','bit'),('bit','packet')]:
        assert (scores[parent] <= scores[child]).all()
    assert all((s <= scores['both']).all() for s in scores.values())
    action = table[bit.astype(int)]
    q = np.arange(20)
    won = y[idx[:,None], q, action]
    scores.update(active=won.sum(0), masked=y[:, q, mask].sum(0),
                  shuffle_x64=shuffle(y, action))
    assert (scores['active'] <= scores['bit']).all()
    assert (scores['masked'] <= scores['blind']).all()
    scores.update(matched(y, packet, bit, action, won))
    for label, field in [(idx%2,'disjoint'),(bit,'different_bit'),(packet,'different_packet')]:
        delta = partition(y, launch*N+label) - scores['launch']
        np.testing.assert_array_equal(delta, scores[field])
    counts = dict(unique_packets=len(np.unique(packet)),
                  different_pairs=(packet[::2]!=packet[1::2]).sum(),
                  bit_pairs=(bit[::2]!=bit[1::2]).sum())
    return scores, counts


def archive(raw, saved):
    # Every historical decoder uses the same fixed moments from 256–271.
    fork = successful(raw['fork_xy'],raw['fork_up'])
    output, packets = [], []
    for s, (l,k) in enumerate(np.ndindex(3,12)):
        x = raw['bit_input'][:,l][:,:,[0,k]].astype(float)
        means = x[:FIT].mean((0,1))
        scale = np.maximum(1e-8, x[:FIT].std((0,1,2)))
        bit = ((x[FIT:] - means.mean(0)) * ((means[1]-means[0])/scale**2)).sum(-1)>0
        for j, arm in enumerate(ARMS):
            table = saved['choices'][s,:,j].reshape(2,20)
            mask = saved['blind_choices'][s,0,j].reshape(20)
            for b in range(2):
                start = FIT + 16*b
                f = slice(start, start+16)
                test = slice(b*16, b*16+16)
                y = fork[f,l][:,:,[0,k],j].reshape(N,20,8)
                data, details = score(y,x[f,:,:,j].reshape(N,60),bit[test,:,:,j].reshape(N),table,mask)
                for key,src in [('active','active'),('masked','masked'),
                                ('launch','unobserved'),('both','ceiling')]:
                    np.testing.assert_array_equal(data[key],4*saved[src][s,test,j].reshape(16,20).sum(0))
                if not k:
                    assert not data['disjoint'].any() and not details['different_pairs']
                    np.testing.assert_array_equal(data['floor'],data['blind'])
                data['fixed'] = (4*saved['fixed'][s,test].reshape(16,20).sum(0)).astype(int)
                key = dict(prefix=arm, block=320+16*b, load_g=LOADS[l], tile=k)
                packets.append(dict(**key, **details))
                for q in range(20):
                    output.append(dict(**key, goal=q//4,radius_mm=RADII[q%4],
                                       **{field:v[q] for field,v in data.items()}))
    return output,packets


def decisions(a, direct, fee, total):
    """Thresholds are exact. 'fee' is in percentage points."""
    threshold = fee*total
    stats = {k: (100*(a[k]-a['blind']) > threshold).all(0) for k in ORACLES[1:]}
    stats['launch_given_family'] = (100*(a['launch']-a['family']) > threshold).all(0)
    stats['floor_given_launch'] = (100*(a['both']-a['launch']) > threshold).all(0)
    stats['launch_given_floor'] = (100*(a['both']-a['floor']) > threshold).all(0)
    control = np.maximum(a['masked']*N, a['shuffle_x64'])
    stats['fixed_motion'] = (100*(a['active']*N-control)>threshold*N).all(0)
    if direct is not None:
        free = np.maximum(direct, a['fixed'])
        stats['arc_wins'] = (100*(a['active']-free)>threshold).all(0)
        stats['arc_decisive'] = stats['arc_wins'] & (100*(control-free*N)<=threshold*N).all(0)
    return stats


def reports(rows, pred):
    price, gains = [], []
    # Archive loop order is setting, prefix, block, goal, radius.
    cols = {k:np.array([r[k] for r in rows]).reshape(36,2,2,5,4).transpose(1,2,0,3,4)
            for k in (*ORACLES,*MATCHED,'active','masked','fixed','shuffle_x64')}
    for j,arm in enumerate(ARMS):
        for g in ['all',*range(5),'mean']:
            def select(x):
                if g=='all':
                    return x
                if g=='mean':
                    return x.sum(-2)
                return x[..., g, :]
            a = {k:select(v[j]) for k,v in cols.items()}
            d = select(cols['active'][0]) if j==1 else None
            total = N*(5 if g=='mean' else 1)
            key = dict(prefix=arm,goal=g,queries=a['blind'][0].size)
            if g!='mean':
                avg = lambda v:100*v.mean()/N
                gains.append(dict(**key,pairs=a['blind'].size*N//2,
                                  **{k:a[k].sum() for k in MATCHED},
                                  blind_pts=avg(a['blind']),
                                  **{k+'_pts':avg(a[k]-a['blind']) for k in ORACLES[1:]},
                                  launch_given_family_pts=avg(a['launch']-a['family']),
                                  floor_given_launch_pts=avg(a['both']-a['launch']),
                                  live_minus_mask_pts=avg(a['active']-a['masked']),
                                  live_minus_shuffle_pts=avg(a['active']-a['shuffle_x64']/N)))
            for fee in (round(100*f) for f in FEES):
                stats = decisions(a,d,fee,total)
                if j==1:
                    selected = 100*select(pred[:,1]-pred[:,0]) > fee * (5 if g=='mean' else 1)
                    stats.update(selected=selected, selected_decisive=selected & stats['arc_decisive'])
                price.append(dict(**key, fee_pts=fee,
                                  **{k:v.sum() for k,v in stats.items()},
                                  **({} if j else {k:None for k in
                                      ('arc_wins','arc_decisive','selected','selected_decisive')})))
    return price,gains


def run(folder):
    raw = bank(ROOT/'bank')
    with np.load(ROOT/'results/decisions.npz',allow_pickle=False) as saved:
        rows, packets = archive(raw,saved)
        price,gains = reports(rows,saved['pred'])
    folder.mkdir(exist_ok=True,parents=True)
    for arm in ARMS:
        save(folder/f'cases_{arm}.csv',(r for r in rows if r['prefix']==arm))
    for name,table in [('packets',packets),('prices',price),('gains',gains)]:
        save(folder/(name+'.csv'),table)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('out',type=Path)
    run(arg.parse_args().out)
