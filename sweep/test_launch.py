"""Cross-check conditional scores without using the scorer's pairing or decoder."""
import csv
from itertools import product
import unittest

import numpy as np

from common import ARMS, FIT, LOADS, RADII, ROOT, bank
from decision import inputs
from launch import paired, pair_capacity, thresholds


def load(path):
    with (ROOT/path).open() as f:
        return list(csv.DictReader(f))


class LaunchTests(unittest.TestCase):
    def test_capacity_exhaustive(self):
        # 64 binary outcomes for two states and three actions, all nine decoders.
        y = np.array(list(product([False,True],repeat=6))).reshape(64,2,1,3)
        bit = np.tile([0,1],(64,1))
        for t in product(range(3),repeat=2):
            cap = pair_capacity(y,np.array(t)[:,None],bit)
            total = 0
            for a,b in y[:,:,0]:
                if (a&b).any():
                    continue
                total += any(a[t[i]] and b[t[j]] for i,j in product(range(2),repeat=2))
            self.assertEqual(int(cap['coverable'][0]),total)
            np.testing.assert_array_equal(cap['coverable'],cap['distinct_coverable'])

    def test_timing_and_permutation(self):
        x = np.zeros((4,2,60))
        x[0,0,19] = x[1,0,20] = x[2,0,59] = 1
        bit = np.array([[0,1],[1,0],[1,0],[1,1]])
        y = np.tile(np.eye(2,dtype=bool)[None,:,None,:],(4,1,1,1))
        hit = np.array([[41,41],[50,60],[70,55],[81,81]])
        c,early = paired(y,x,hit,bit,bit[:,:,None])
        self.assertEqual(early,1)
        for k in ('precontact','first40','first50','first60','identical','both'):
            self.assertEqual(c[k][0],1)
        wins = []
        for flags in product([0,1],repeat=4):
            wins.append(sum(y[i,j,0,bit[i,j^flags[i]]] for i,j in np.ndindex(4,2)))
        self.assertEqual(c['null_x2'][0],2*np.mean(wins))
        with self.assertRaises(ValueError):
            paired(y,x[:,:,:40],hit,bit,bit[:,:,None])

    def test_tie_and_direction(self):
        # At fee 0 a tie in one block precludes a strict repeat.
        live = np.array([[1,1],[1,1]])*64
        null = np.array([[0,0],[0,1]])*64
        v = dict(active=live,mask=null,shuffle=null,launch=null,floor=null)
        t = thresholds(v,np.zeros_like(live),np.array([True,True]),0,64)
        self.assertEqual(t['access_all'],1)
        self.assertEqual(t['decisive_launch'],1)
        self.assertEqual(t['survives_floor'],0)

    def test_price_repeat(self):
        def key(r):
            return tuple(r[k] for k in ('block','load_g','tile','goal','radius_mm'))
        arc = {key(r):r for r in load('channels/cases_2.csv')}
        direct = {key(r):r for r in load('channels/cases_6.csv')}
        data = {(key(r),r['axis']):r for r in load('launch/cases_2.csv')}
        self.assertEqual(len(arc),1440)
        for report in load('launch/prices.csv'):
            if report['prefix']!='2' or report['goal']!='all':
                continue
            cost = 64*int(report['fee_pts'])/100
            for axis in ('launch','floor'):
                access, wins, survives, decisive = 0,0,0,0
                for query in arc:
                    if query[0]!='320':
                        continue
                    keys = [query, ('336',*query[1:])]
                    a = [int(arc[k]['active']) for k in keys]
                    val = [int(data[k,axis]['null_x2'])/2 for k in keys]
                    free = [max(int(arc[k]['fixed']),int(direct[k]['active'])) for k in keys]
                    access += all(x-y>cost for x,y in zip(a,val))
                    win = all(x-y>cost for x,y in zip(a,free))
                    wins += win
                    survives += win and all(x-y>cost for x,y in zip(val,free))
                    decisive += win and all(x-y<=cost for x,y in zip(val,free))
                for k,v in [('access_'+axis,access),('arc_wins',wins),('survives_'+axis,survives),
                            ('decisive_'+axis,decisive)]:
                    self.assertEqual(v,int(report[k]))

    def test_independent_archive(self):
        raw = bank(ROOT/'bank')
        cases = {}
        for arm in ARMS:
            baseline = load(f'channels/cases_{arm}.csv')
            paired_rows = load(f'launch/cases_{arm}.csv')
            self.assertEqual(len(paired_rows),2880)
            for i,r in enumerate(paired_rows):
                key = (arm,r['axis'],int(r['block']),float(r['load_g']),int(r['tile']),
                       int(r['goal']),int(r['radius_mm']))
                self.assertNotIn(key,cases)
                cases[key] = r
                if r['axis']=='floor':
                    old = baseline[i//40*20+i%20]
                    for current,prior in [('conflict','disjoint'),('bit','different_bit'),
                                          ('action','different_action'),('both','win_both')]:
                        self.assertEqual(r[current],old[prior])
                    self.assertEqual(int(r['conflict'])-int(r['identical']),int(old['different_packet']))
        with np.load(ROOT/'results/decisions.npz',allow_pickle=False) as archive:
            for l,k in np.ndindex(3,12):
                packets,y,_ = inputs(raw,l,k)
                centers = packets[:FIT].mean((0,1))
                scale = np.maximum(1e-8,packets[:FIT].std((0,1,2)))
                dist = [np.square((packets[FIT:]-center)/scale).sum(-1) for center in centers]
                bit = (dist[1]<dist[0]).astype(int)
                for j,block in np.ndindex(2,2):
                    ix = slice(16*block,16*block+16)
                    actions = archive['choices'][12*l+k,:,j]
                    actual = actions[bit[ix,:,:,j]]
                    win = y[FIT:][ix,:,:,j]
                    sense = packets[FIT:][ix,:,:,j].reshape(16,2,2,3,20)
                    hit = np.take(raw['hit'][FIT:][ix,l,...,ARMS[j]],[0,k],axis=2)
                    take = lambda a: np.take_along_axis(win,a[:,:,:,None],axis=3).squeeze(3)
                    ok = take(actual)
                    possible = take(np.broadcast_to(actions[0],actual.shape)) | take(
                               np.broadcast_to(actions[1],actual.shape))
                    for axis,name in [(1,'launch'),(2,'floor')]:
                        other = take(np.flip(actual,axis=axis))
                        dis = win.any(3).all(axis) & ~win.all(axis).any(2)
                        difference = np.diff(sense,axis=axis).squeeze(axis).any(-1)
                        pre = (difference & (np.array([40,50,60])<hit.min(axis)[...,None])).any(-1)
                        cover = dis & possible.all(axis)
                        distinct = np.diff(bit[ix,:,:,j],axis=axis).squeeze(axis)!=0
                        scores = dict(conflict=dis.sum((0,1)), precontact=dis[pre].sum(0),
                                      coverable=cover.sum((0,1)),distinct_coverable=cover[distinct].sum(0),
                                      both=(dis & ok.all(axis)).sum((0,1)),
                                      null_x2=ok.sum((0,1,2))+other.sum((0,1,2)),
                                      helped=(ok&~other).sum((0,1,2)),hurt=(other&~ok).sum((0,1,2)))
                        for g,i in np.ndindex(5,4):
                            row=cases[ARMS[j],name,320+16*block,LOADS[l],k,g,RADII[i]]
                            for field,v in scores.items():
                                self.assertEqual(int(row[field]),v[g,i])


if __name__=='__main__':
    unittest.main()
