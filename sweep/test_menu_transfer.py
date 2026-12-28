"""Independent coverage calculations with sets of states and explicit action tuples."""
import csv
from itertools import combinations
import unittest

import numpy as np

from common import FIT,ROOT
from menu_transfer import score,subsets


def rows(name):
    with (ROOT/name).open() as f:
        return list(csv.DictReader(f))


def brute(fit,test):
    train=[set(np.flatnonzero(col)) for col in fit.reshape(-1,8).T]
    held=[set(np.flatnonzero(col)) for col in test.reshape(-1,8).T]
    states=set.union(*held)
    pairs={}
    for axis,gap in [('launch',2),('floor',1)]:
        pairs[axis]=[(i,i+gap) for i in states if not i&gap and i+gap in states
                     and all(i not in h or i+gap not in h for h in held)]
    blocks=[set(range(i,i+64)) for i in (0,64)]
    best=[max(len(b&h) for h in held) for b in blocks]
    for k in range(1,9):
        counts={m:len(set.union(*(train[a] for a in m))) for m in combinations(range(8),k)}
        top=max(counts.values())
        menus=[m for m,n in counts.items() if n==top]
        union=[set.union(*(held[a] for a in m)) for m in menus]
        gains=[min(len(h&b)-n for n,b in zip(best,blocks)) for h in union]
        row=dict(ties=len(menus),minimum=min(gains),sum_gain=sum(gains),maximum=max(gains))
        for axis,p in pairs.items():
            won=[sum(i in h and j in h for i,j in p) for h in union]
            row.update({axis+'_min':min(won),axis+'_sum':sum(won),axis+'_max':max(won)})
        yield row


class TransferTests(unittest.TestCase):
    def test_fitting_only(self):
        y=np.zeros((FIT,2,2,8),dtype=bool)
        self.assertEqual([len(x) for x in subsets(y)],[8,28,56,70,56,28,8,1])
        with self.assertRaises(ValueError):
            subsets(np.concatenate([y]*3))
        y[...,1]=True
        self.assertEqual(list(subsets(y)[0]),[1])
        other=np.zeros((32,2,2,8),dtype=bool)
        other[...,4]=True
        first=next(score(other,subsets(y),[4,4]))
        self.assertEqual((first['minimum'],first['hindsight'],first['frozen']),(-64,0,0))

    def test_independent_ties(self):
        rng=np.random.default_rng(62504)
        for rate in (0.,.04,.2,.6,1.):
            a=rng.random((FIT,2,2,8))<rate
            b=rng.random((32,2,2,8))<.15
            for row,ref in zip(score(b,subsets(a),[1,2]),brute(a,b),strict=True):
                self.assertEqual({k:int(row[k]) for k in ref},ref)

    def test_every_ceiling(self):
        historic=rows('menu_capacity/queries.csv')
        fields=list(historic[0])[:5]
        key=lambda r:tuple(r[x] for x in fields)
        ref={key(r):r for r in historic}
        self.assertEqual(len(ref),1440)
        seen=set()
        for arm in [2,6]:
            for r in rows(f'menu_transfer/queries_{arm}.csv'):
                old=ref[key(r)]
                n=r['size']
                seen.add((key(r),n))
                self.assertEqual(int(r['hindsight']),int(old['gain_'+n]))
                self.assertEqual(int(r['frozen']),int(old['gain_frozen']))
                self.assertLessEqual(int(r['maximum']),int(r['hindsight']))
                for axis in ['launch','floor']:
                    self.assertLessEqual(int(r[axis+'_max']),int(old[axis+'_'+n]))
                if n=='8':
                    self.assertEqual(r['minimum'],r['hindsight'])
        self.assertEqual(len(seen),1440*8)
