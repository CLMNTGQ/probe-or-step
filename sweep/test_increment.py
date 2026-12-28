"""Cross-check prefix masking, finite-state bounds, and strict repeated comparisons."""
import csv
from collections import defaultdict
from itertools import permutations, product
import unittest

import numpy as np

from common import ARMS, FIT, LOADS, RADII, ROOT, bank
from decision import inputs
from increment import compare, grouped_shuffle, reveal


def load(name):
    with (ROOT/'increment'/name).open() as f:
        return list(csv.DictReader(f))


def cases(a,b):
    rows = load(f'cases_{a}_{b}.csv')
    assert len(rows)==2880
    return {(int(r['prefix']),int(r['block']),float(r['load_g']),int(r['tile']),
             int(r['goal']),int(r['radius_mm'])):r for r in rows}


class IncrementTests(unittest.TestCase):
    def test_mask(self):
        x = np.full((2,60),3.)
        center = np.full(60,3.)
        weight = np.ones(60)
        for end,t in [(20,40),(40,50),(60,60)]:
            v = x.copy()
            v[0,end-1] += 1
            v[:,end:] = np.nan
            np.testing.assert_array_equal(reveal(v,center,weight,t),[True,False])
            v[0,end-1] = np.nan
            with self.assertRaises(ValueError):
                reveal(v,center,weight,t)
        with self.assertRaises(ValueError):
            reveal(x,center,weight,41)

    def test_mixed_class_sizes(self):
        # Exhaustive exchanges over all 2! x 3! permutations, one singleton.
        labels = [8,8,2,2,2,5]
        bit = np.array([0,1,1,0,1,1])
        y = np.eye(2,dtype=bool)[bit][:,None,:]
        num,den = grouped_shuffle(y,bit[:,None],labels)
        totals = []
        for a,b in product(permutations((0,1)),permutations((2,3,4))):
            totals.append(sum(int(y[i,0,bit[j]]) for i,j in enumerate((*a,*b,5))))
        self.assertEqual(num[0]*len(totals),sum(totals)*den)
        self.assertLess(num[0],6*den)

    def test_new_vs_redundant_signal(self):
        # Both packets allow a perfect late decision. Only one splits early classes.
        sign = np.tile([-1,1],32)
        x = np.zeros((64,60))
        x[:,40] = sign
        y = np.zeros((64,20,8),bool)
        y[np.arange(64),:,(sign>0).astype(int)] = True
        table = np.tile([[0],[1]],(1,20))
        weight = np.zeros(60)
        weight[40] = 1
        for redundant in [False,True]:
            if redundant:
                x[:,0] = sign
            scores,info = compare(x,y,table,np.zeros(60),weight,(50,60))
            np.testing.assert_array_equal(scores['late']-scores['early'],32)
            expected = 64 if redundant else 32
            np.testing.assert_array_equal(scores['conditional_num'],expected*info['denominator'])
            np.testing.assert_array_equal(scores['oracle_early'],expected)
            np.testing.assert_array_equal(scores['oracle_late'],64)

    def test_archive(self):
        # Use squared distances on truncated packets. Group with Python tuples.
        raw = bank(ROOT/'bank')
        reports = {(a,b):cases(a,b) for a,b in [(40,50),(40,60),(50,60)]}
        with np.load(ROOT/'results/decisions.npz',allow_pickle=False) as archive:
            tables = archive['choices']
        for l,k in np.ndindex(3,12):
            packets,y,_ = inputs(raw,l,k)
            for j,block in np.ndindex(2,2):
                fit = packets[:FIT,:,:,j]
                centers = fit.mean((0,1))
                scale = np.maximum(1e-8,fit.std((0,1,2)))
                ix = slice(FIT+16*block,FIT+16*block+16)
                x = packets[ix,:,:,j].reshape(64,60)
                table = tables[12*l+k,:,j].reshape(2,20)
                win = y[ix,:,:,j].reshape(64,8,20)
                left,right = [win[:,row,np.arange(20)] for row in table]
                groups,bits,oracle,won = {},{},{},{}
                for end,t in [(20,40),(40,50),(60,60)]:
                    d0,d1 = [np.square((x[:,:end]-c[:end])/scale[:end]).sum(1) for c in centers]
                    bits[t] = d1<d0
                    won[t] = np.where(bits[t][:,None],right,left)
                    by = defaultdict(list)
                    for i,row in enumerate(x[:,:end]):
                        by[tuple(row)].append(i)
                    groups[t] = list(by.values())
                    oracle[t] = sum(np.maximum(left[g].sum(0),right[g].sum(0)) for g in groups[t])
                for (a,b),rows in reports.items():
                    expected = np.zeros(20)
                    for group in groups[a]:
                        r = bits[b][group].mean()
                        expected += (1-r)*left[group].sum(0)+r*right[group].sum(0)
                    changed = table[bits[a].astype(int)]!=table[bits[b].astype(int)]
                    totals = dict(early=won[a].sum(0),late=won[b].sum(0),
                                  gains=(won[b]&~won[a]).sum(0),losses=(won[a]&~won[b]).sum(0),
                                  changed=changed.sum(0),oracle_early=oracle[a],oracle_late=oracle[b])
                    for q in range(20):
                        row = rows[ARMS[j],320+16*block,LOADS[l],k,q//4,RADII[q%4]]
                        for name,count in totals.items():
                            self.assertEqual(int(row[name]),count[q])
                        self.assertEqual(int(row['conditional_num']),expected[q]*int(row['denominator']))
                        if a==50:
                            self.assertEqual(expected[q],totals['late'][q])
                            self.assertEqual(oracle[a][q],oracle[b][q])

    def test_strict_prices(self):
        reports = load('prices.csv')
        for a,b in [(40,50),(40,60),(50,60)]:
            records = cases(a,b)
            for arm in ARMS:
                for r in reports:
                    if (int(r['prefix']),int(r['from_ms']),int(r['to_ms']),r['goal'])!=(arm,a*20,b*20,'all'):
                        continue
                    fee = int(r['fee_pts'])*64/100
                    totals = defaultdict(int)
                    for query in product(LOADS,range(12),range(5),RADII):
                        outcomes = []
                        for block in (320,336):
                            v = records[(arm,block,*query)]
                            late = int(v['late'])
                            ahead = late-int(v['early'])>fee
                            cond = late-int(v['conditional_num'])/int(v['denominator'])>fee
                            control = late-max(int(v['masked']),int(v['shuffle_x64'])/64)>fee
                            free = max(int(v['forward']),int(v['fixed']))
                            outcomes.append(dict(earlier=ahead,conditional=cond,incremental=ahead and cond,
                                                 all_controls=ahead and cond and control,
                                                 oracle=int(v['oracle_late'])-int(v['oracle_early'])>fee,
                                                 wins=late-free>fee,
                                                 survive=late-free>fee and int(v['early'])-free>fee,
                                                 reversed=late-free>fee and int(v['early'])-free<=fee))
                        for name in outcomes[0]:
                            totals[name] += all(x[name] for x in outcomes)
                    for name,v in totals.items():
                        if r[name]:
                            self.assertEqual(int(r[name]),v)


if __name__=='__main__':
    unittest.main()
