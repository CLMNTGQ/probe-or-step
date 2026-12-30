"""Synthetic attribution tests and a separate decimal check of the archive."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import product
import unittest

from bounds import ROOT, audit, category, certificate, fixed, inspect, masks


def binary(q):
    return ((1-q, q), (q, 1-q))


def candidate(early, late, p=.5):
    return fixed(({0}, {24}), p, binary(early), binary(late))


class TestBounds(unittest.TestCase):
    def test_outcome_sets_and_endpoints(self):
        for a, b, name, ideal in [
                ({0, 1}, {0, 1}, 'shared', 1.), ({2}, {2, 4}, 'shared', 1.),
                ({1}, {0}, 'conflict', 1.), ({0}, set(), 'one', .7),
                (set(), {0}, 'one', .3), (set(), set(), 'neither', 0.)]:
            self.assertEqual(category(a, b), name)
            r = fixed((a, b), .3, binary(.5), binary(0))
            self.assertAlmostEqual(r['two'], ideal)
            self.assertAlmostEqual(r['perfect'], ideal)
            if name != 'conflict':
                self.assertAlmostEqual(r['free'], ideal)
        r = {f'x200_{i}': 0. for i in range(25)}
        r.update(x200_0=7.5, x200_1=12.5, x200_2=12.500001)
        self.assertEqual(masks((r, r), 10), ({0, 1}, {0, 1}))

    def test_channel_identities(self):
        for q, u, p in product((0., .1, .2, .5), (0., .15, .5), (0., .2, .5, .8, 1.)):
            r = candidate(q, u, p)
            self.assertAlmostEqual(r['free'], 1 - min(p, 1-p, q))
            if p == .5:
                self.assertAlmostEqual(r['two'], 1 - min(q, u))
            if u == .5:
                self.assertAlmostEqual(r['free'], r['two'])
            self.assertLessEqual(r['exchanged'], r['free'] + 1e-12)

    def test_tied_free_launch_and_exact_price_tie(self):
        menu = {0.: candidate(.3, .5), .24: candidate(.3, .1)}
        r = audit(menu, 5)
        self.assertEqual(r['free_ties'], '0.0 0.24')
        self.assertEqual((r['buy'], r['change']), (1, 0))
        self.assertAlmostEqual(r['extra'], 0.)
        self.assertEqual(audit(menu, 20)['buy'], 0)
        self.assertAlmostEqual(audit(menu, 20)['net'], 0.)

    def test_perfect_launch_comparison_can_miss_a_real_change(self):
        # The free and paid channels favor different launches. Perfect identity erases this.
        menu = {0.: dict(candidate(.2, .5), gap40=2., gap100=0.),
                .24: dict(candidate(.4, .01), gap40=1., gap100=7.)}
        self.assertEqual(certificate(menu, .5)[0], 'unresolved')
        r = audit(menu, 5)
        self.assertEqual((r['buy'], r['change']), (1, 1))
        self.assertAlmostEqual(r['extra'], .14)
        self.assertAlmostEqual(r['ideal_extra'], 0.)

    def test_frozen_records(self):
        for folder, count, shifted in [('fixtures', 576, 0), ('active_test', 720, 270)]:
            rows, stress = inspect(folder)
            self.assertEqual((len(rows), len(stress)), (count, shifted))
            self.assertTrue(all(r['headroom'] < 1e-12 for r in stress))
            self.assertEqual(sum(r['change'] for r in rows), 0)

    def test_independent_decimal_audit(self):
        # Decode successes as bit masks using exact decimal strings, without the scorer.
        table = defaultdict(dict)
        for folder in ('fixtures', 'active_test'):
            with (ROOT/folder/'results/motions.csv').open() as f:
                for r in csv.DictReader(f):
                    if r.get('k', '200') != '200':
                        continue
                    for goal in (-10, 10):
                        mask = sum(1 << i for i in range(25)
                                   if abs(Decimal(r[f'x200_{i}'])-goal) <= Decimal('2.5'))
                        key = (r.get('contrast', 'threshold'), r.get('level', r.get('link')),
                               r['kg'], goal, r['launch'])
                        names = ('x40', 'x100') if folder == 'fixtures' else ('early_mm', 'late_mm')
                        table[key][r['world']] = (mask, *(Decimal(r[col]) for col in names))
        contexts = defaultdict(dict)
        for key, worlds in table.items():
            (a, x, y), (b, u, v) = worlds['0'], worlds['1']
            contexts[key[:-1]][key[-1]] = (a & b, bool(a and b), abs(x-u), abs(y-v))
        counts = Counter()
        for key, launches in contexts.items():
            if any(row[0] for row in launches.values()):
                counts['shared'] += 1
                continue
            gaps = [row[2:] for row in launches.values() if row[1]]
            if not gaps:
                counts['infeasible'] += 1
                continue
            self.assertIn(tuple(map(max, zip(*gaps))), gaps)
            self.assertEqual(key[0], 'stiffness')
            counts['dominant'] += 1
            if len(gaps) == 1:
                self.assertEqual(gaps, [(0, 0)])
                counts['blind'] += 1
        self.assertEqual(counts, dict(shared=58, infeasible=9, dominant=11, blind=1))


if __name__ == '__main__':
    unittest.main()
