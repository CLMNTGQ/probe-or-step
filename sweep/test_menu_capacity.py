"""Independent exhaustive checks using sets of successful state indices."""
import csv
from itertools import combinations
from pathlib import Path
import unittest

import numpy as np

from common import ARMS,FIT,GOALS,LOADS,RADII,ROOT,bank
from menu_capacity import bounds


def rows(name):
    with (ROOT/name).open() as f:
        return list(csv.DictReader(f))


def brute(y,saved):
    # State indices vary first by floor, then by launch. Use sets instead of action masks.
    states = y.reshape(-1,8)
    success = [set(np.flatnonzero(col)) for col in states.T]
    feasible = set.union(*success)
    conflicts = {}
    for axis,gap in [('floor',1),('launch',2)]:
        conflicts[axis] = [(i,i+gap) for i in sorted(feasible) if not i&gap and i+gap in feasible
                           and not any(i in s and i+gap in s for s in success)]
    blocks = [set(x) for x in np.array_split(np.arange(len(states)),2)]
    best = [max(len(b&s) for s in success) for b in blocks]
    def score(subset):
        hits = set.union(*(success[j] for j in subset))
        return (sum(i in hits and j in hits for i,j in conflicts['launch']),
                sum(i in hits and j in hits for i,j in conflicts['floor']),
                min(len(hits&b)-n for b,n in zip(blocks,best)))
    results = {}
    for k in range(9):
        choices = combinations(range(8),k) if k else [saved]
        maxima = map(max,zip(*(score(combo) for combo in choices)))
        for key,value in zip(('launch','floor','gain'),maxima,strict=True):
            results[key+'_'+(str(k) if k else 'frozen')] = value
    return results


class MenuTests(unittest.TestCase):
    def test_artificial(self):
        for fill in (0,1):
            y = np.full((2,2,2,8),fill,dtype=bool)
            self.assertEqual(set(bounds(y,[1,1]).values()),{0})
        y = np.eye(8,dtype=bool).reshape(2,2,2,8)
        out = bounds(y,[0,1])
        self.assertEqual(out['gain_2'],0)
        self.assertEqual(out['gain_8'],3)
        self.assertEqual(out['launch_8'],4)
        self.assertEqual(out['floor_8'],4)
        self.assertEqual(out,brute(y,[0,1]))
        with self.assertRaises(ValueError):
            bounds(y[:1],[1,1])

    def test_archived_conflicts(self):
        stored = rows('menu_capacity/queries.csv')
        for arm in ARMS:
            old = rows(f'launch/cases_{arm}.csv')
            for axis in ('launch','floor'):
                data = [r for r in old if r['axis']==axis]
                new = [r for r in stored if int(r['prefix'])==arm]
                self.assertEqual(len(new),720)
                for x,y in [('conflict','8'),('coverable','frozen')]:
                    self.assertEqual(sum(int(r[x]) for r in data),sum(int(r[axis+'_'+y]) for r in new))

    def test_independent_ceiling(self):
        raw = bank(ROOT/'bank')
        with np.load(ROOT/'results/decisions.npz',allow_pickle=False) as f:
            choices = f['choices']
        for r in rows('menu_capacity/queries.csv'):
            a = ARMS.index(int(r['prefix']))
            l = LOADS.index(float(r['load_g']))
            k = int(r['tile'])
            g = int(r['goal'])
            radius = float(r['radius_mm'])
            score = choices[12*l+k,:,a,g,RADII.index(radius)]
            xy = raw['fork_xy'][FIT:,l][:,:,[0,k],a].astype(float)*1000
            up = raw['fork_up'][FIT:,l][:,:,[0,k],a]
            won = (np.linalg.norm(xy-GOALS[g],axis=-1)<=radius) & (up>=.5)
            if won.any():
                result = brute(won,score)
            else:
                result = {k:0 for k in list(r)[5:]}
            self.assertEqual(result,{k:int(r[k]) for k in list(r)[5:]})
