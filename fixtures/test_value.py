"""Independent checks for the exact decision bound and the correction fork."""
from math import erf, exp, sin, sqrt
from itertools import product
import unittest

import numpy as np

from value import (CASES, PAIRS, LAUNCH, CORR, GOALS, PRIORS, branches, evaluate,
                   choose, scores, price_rows)


def response(t, m, k):
    """Impulse response at level 0, with unit change in velocity."""
    d = 3 / (2 * m)
    omega = sqrt(k / m - d*d)
    return 1000 * exp(-d * t) * sin(omega * t) / omega


def brute(x, p, goal):
    # Collapse the 25 suffixes into distinct two-world outcomes in original order.
    lookup = {}
    for i, pair in enumerate(x[:, 2:].T):
        lookup.setdefault(tuple(abs(pair - goal) <= 2.5), i)
    menus = list(lookup)
    probs = [1 - p, p]
    early, late = [], []
    for t, target in [(0, early), (1, late)]:
        cutoff = (x[0, t] + x[1, t]) / 2
        for position in x[:, t]:
            hit = .5 * (1 + erf((position - cutoff) / (1.5 * sqrt(2))))
            target.append([1 - hit, hit])
    joint = {(w, f, b): probs[w] * early[w][f] * late[w][b]
             for w, f, b in product(range(2), repeat=3)}
    # Exhaustive search over deterministic free-bit and two-bit policy tables.
    only_free = max(sum(m[f][w] * z for (w, f, b), z in joint.items())
                    for m in product(menus, repeat=2))
    both = max(sum(m[2*f+b][w] * z for (w, f, b), z in joint.items())
               for m in product(menus, repeat=4))
    return only_free, both, joint


class BoundTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.x, _ = branches(.002)
        cls.fixed, cls.choices = scores(cls.x)

    def test_linear_superposition(self):
        for i, (name, level, mass) in enumerate(CASES):
            if level != 0:
                continue
            for w, (k, _) in enumerate(PAIRS[name]):
                target = LAUNCH[:, None]*response(.2, mass, k) + CORR*response(.1, mass, k)
                np.testing.assert_allclose(self.x[i, w, :, 2:], target, rtol=0, atol=.0001)

    def test_bit_controls(self):
        y = np.zeros((2, 25), dtype=bool)
        y[0, 0] = y[1, 1] = True
        p = np.array([.5, .5])
        fair = np.full((2, 2), .5)
        for f, b, expected in [(fair, fair, (.5, .5, .5)), (fair, np.eye(2), (1., .5, .5)),
                               (np.eye(2), fair, (1., 1., 1.))]:
            r = evaluate(y, p, f, b)
            self.assertEqual((r["two"], r["free"], r["exchanged"]), expected)
        self.assertEqual(choose(np.array([.5, .5 + 1e-13])), 0)

    def test_exhaustive_decoders_and_exchange(self):
        processed = 0
        for i, j, goal, p in product(range(len(CASES)), range(len(LAUNCH)), GOALS, PRIORS):
            x = self.x[i, :, j]
            u, v, joint = brute(x, p, goal)
            c, level, m = CASES[i]
            row = next(r for r in self.fixed if (r['contrast'], r['level'], r['kg'], r['goal_mm'],
                        r['p'], r['launch']) == (c, level, m, goal, p, LAUNCH[j]))
            self.assertAlmostEqual(u, row["free"], 10)
            self.assertAlmostEqual(v, row["two"], 10)
            # Exchange with an independent pair of world and packet, keeping its free bit.
            actions = list(map(int, row['two_rule'].split()))
            exchange = 0.
            for (w, f, _), a in joint.items():
                normalizer = sum(z for (_, same, _), z in joint.items() if f == same)
                for (_, same, b), z in joint.items():
                    if f == same and abs(x[w, 2 + actions[2*f+b]] - goal) <= 2.5:
                        exchange += a * z / normalizer
            self.assertAlmostEqual(exchange, row['exchanged'], 10)
            processed += 1
        self.assertEqual(processed, 576)

    def test_null_and_charge(self):
        self.assertEqual(len(self.choices), 144)
        for row in price_rows(self.choices):
            self.assertAlmostEqual(row["net_pts"], 100*(row["two"]-row["free"]) - row["fee_pts"])
            if row["contrast"] == "relaxation" and row["level"] == 0:
                self.assertAlmostEqual(row["gain_pts"], 0.)
                self.assertEqual(row["buy"], 0)
                self.assertEqual(row["beats_both"], 0)

    def test_reversal_and_labels(self):
        y, _ = branches(.001)
        np.testing.assert_array_equal(y, branches(.001, True))
        for g in GOALS:
            np.testing.assert_array_equal(abs(self.x[..., 2:] - g) <= 2.5,
                                          abs(y[..., 2:] - g) <= 2.5)
        def decisions(choices):
            return [(r['buy'], r['beats_both']) for r in price_rows(choices) if r['fee_pts']==5]
        self.assertEqual(decisions(self.choices), decisions(scores(y)[1]))
