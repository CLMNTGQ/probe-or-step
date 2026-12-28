"""Small exact controls and an independent decode of the archived packet rule."""
import csv
from itertools import product, permutations
import unittest

import numpy as np

from common import ARMS, FIT, LOADS, RADII, ROOT, bank
from decision import apply, decoder, inputs
from channels import N, decisions, partition, score, shuffle


class TestChannels(unittest.TestCase):
    def test_partition_exhaustive(self):
        for cells in product((False, True), repeat=8):
            y = np.array(cells).reshape(4,1,2)
            for msg in [(0,0,0,0),(0,0,1,1),(0,1,0,1),(0,1,2,3)]:
                best = max(sum(int(y[i,0,rule[v]]) for i,v in enumerate(msg))
                           for rule in product(range(2),repeat=max(msg)+1))
                self.assertEqual(partition(y,msg)[0],best)
        with self.assertRaises(ValueError):
            partition(y.astype(float),[0,1,2,3])

    def test_shuffle_exact(self):
        y = np.array([[True,False],[False,True],[True,True],[False,False]])[:,None,:]
        a = np.array([1,1,1,0])
        wins = [sum(y[i,0,c] for i,c in enumerate(p)) for p in permutations(a)]
        self.assertEqual(shuffle(y,a[:,None])[0],4*np.mean(wins))

    def test_matched_controls(self):
        y = np.zeros((N,20,8),bool)
        y[::2,:,0] = y[1::2,:,1] = True
        x = np.zeros((N,60))
        bit = np.zeros(N,bool)
        action = np.repeat(np.arange(2)[:,None],20,axis=1)
        def run():
            return score(y,x,bit,action,action[0])[0]
        np.testing.assert_array_equal(run()['different_packet'],0)
        x[1::2,0]=1
        np.testing.assert_array_equal(run()['different_packet'],32)
        np.testing.assert_array_equal(run()['different_bit'],0)
        bit[1::2]=True
        np.testing.assert_array_equal(run()['win_both'],32)
        np.testing.assert_array_equal(run()['launch'],32)
        np.testing.assert_array_equal(run()['floor'],64)
        action[1]=0
        np.testing.assert_array_equal(run()['different_action'],0)
        y[1::2,:,0]=True
        np.testing.assert_array_equal(run()['disjoint'],0)
        x[0,0]=np.nan
        with self.assertRaises(ValueError):
            run()

    def test_ties_and_repeats(self):
        zeros = np.zeros((2,2),int)
        data = {k:zeros for k in ('family','blind','both','masked','floor','packet',
                                  'bit','launch','shuffle_x64','fixed')}
        data['active'] = np.array([[32,33],[33,33]])
        results = decisions(data,zeros,50,N)
        np.testing.assert_array_equal(results['fixed_motion'],[False,True])
        np.testing.assert_array_equal(results['arc_decisive'],[False,True])

    def test_independent_replay(self):
        raw = bank(ROOT/'bank')
        cases={}
        for arm in ARMS:
            with (ROOT/'channels'/f'cases_{arm}.csv').open() as f:
                for r in csv.DictReader(f):
                    key=tuple(int(float(r[k])*2) if k=='load_g' else int(r[k]) for k in
                              ('prefix','block','load_g','tile','goal','radius_mm'))
                    self.assertNotIn(key,cases)
                    cases[key]=r
        self.assertEqual(len(cases),2880)
        with np.load(ROOT/'results/decisions.npz',allow_pickle=False) as saved:
            for l,k in np.ndindex(3,12):
                obs,y,_=inputs(raw,l,k)
                bit=apply(obs[FIT:],decoder(obs[:FIT])).astype(int)
                for b,j in np.ndindex(2,2):
                    t=slice(16*b,16*b+16)
                    z=y[FIT:][t,:,:,j]
                    pkt=obs[FIT:][t,:,:,j]
                    msg=bit[t,:,:,j]
                    action=saved['choices'][12*l+k,:,j][msg]
                    win=np.take_along_axis(z,action[:,:,:,None],axis=3).squeeze(3)
                    a,v=z[:,:,0],z[:,:,1]
                    dis=a.any(2)&v.any(2)&~(a&v).any(2)
                    diff=(pkt[:,:,0]!=pkt[:,:,1]).any(2)
                    changed=msg[:,:,0]!=msg[:,:,1]
                    # Direct maxima after summing hidden axes in count space.
                    values=dict(
                        floor=z.sum((0,1)).max(1).sum(0),
                        launch=z.sum(2).max(2).sum((0,1)),
                        blind=z.sum((0,1,2)).max(0),
                        family=z.sum((1,2)).max(1).sum(0),
                        both=z.any(3).sum((0,1,2)),
                        bit=sum(z[msg==i].sum(0).max(0) for i in range(2)),
                        active=win.sum((0,1,2)),disjoint=dis.sum((0,1)),
                        different_packet=dis[diff].sum(0), different_bit=dis[changed].sum(0),
                        different_action=(dis&(action[:,:,0]!=action[:,:,1])).sum((0,1)),
                        win_both=(dis&win.all(2)).sum((0,1)))
                    for g,h in np.ndindex(5,4):
                        row=cases[ARMS[j],320+16*b,int(2*LOADS[l]),k,g,RADII[h]]
                        for name,x in values.items():
                            self.assertEqual(int(row[name]),x[g,h])
