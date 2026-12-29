import csv
from pathlib import Path
import unittest
from decision import decision

ROOT=Path(__file__).resolve().parent


def read(name):
    with (ROOT/'results'/name).open() as f:
        return list(csv.DictReader(f))


def example(free,paid):
    return dict(free=free,two=paid,blind=0,perfect=1,uninterrupted=0,exchanged=free,activated=1)


class Decision(unittest.TestCase):
    def test_tied_free_launch(self):
        options=[example(.7,.7),example(.7,.9),example(.5,.8),example(.5,.5)]
        r=decision(options,.42,5)
        self.assertEqual((r['buy'],r['must_change']),(1,0))
        self.assertAlmostEqual(r['extra_pts'],0)
        options[1]=example(.6,.9)
        r=decision(options,.42,5)
        self.assertEqual((r['buy'],r['must_change']),(1,1))
        self.assertAlmostEqual(r['extra_pts'],15)
        self.assertEqual(decision(options,.42,20)['buy'],0)

    def test_recount(self):
        rows=read('prices.csv')
        fixed=read('launches.csv')
        self.assertEqual((len(rows),len(fixed)),(720,540))
        for r in rows:
            options=[q for q in fixed if float(q['launch'])<=float(r['cap']) and
                     all(q[k]==r[k] for k in ('kg','goal_mm','link','p'))]
            f=max(float(q['free']) for q in options)
            ties=[q for q in options if f-float(q['free'])<1e-11]
            self.assertEqual(set(map(float,r['free_ties'].split())),{float(q['launch']) for q in ties})
            fee=float(r['fee_pts'])/100
            b=max(float(q['two']) for q in options)-fee
            stay=max(f,max(float(q['two']) for q in ties)-fee)
            self.assertAlmostEqual(100*(b-f),float(r['net_pts']))
            self.assertAlmostEqual(100*(b-stay),float(r['extra_pts']))
            self.assertEqual(int(r['buy']),int(b>f+1e-12))
            self.assertEqual(int(r['must_change']),int(b>stay+1e-12 and b>float(r['exchange'])+1e-12))

    def test_oracle_bound(self):
        rows=[r for r in read('prices.csv') if (r['cap'],r['fee_pts'],r['p'])==('0.6','5','0.5')]
        self.assertEqual(len(rows),30)
        self.assertEqual(sum(float(r['blind'])==1 for r in rows),26)
        for r in rows:
            self.assertEqual(r['blind'],r['perfect'])
            self.assertEqual(r['wait_free'],r['perfect'])
        r,=read('checks.csv')
        for k in ('flips','buy_flips_5','change_flips_5','stress_flips'):
            self.assertEqual(int(r[k]),0)
        self.assertLess(float(r['null_max_pts']),1e-9)
