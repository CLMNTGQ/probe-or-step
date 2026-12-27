"""Controls for the offline 50 + 70 engineering audit."""
import unittest
from itertools import product

import numpy as np

if __package__:
    from .decision_boundary import PROBE, Public, choose_suffix, schedule
    from .resolution import COMMAND, check_trace, net_bounds, report, score
else:
    from decision_boundary import PROBE, Public, choose_suffix, schedule
    from resolution import COMMAND, check_trace, net_bounds, report, score


class Resolution(unittest.TestCase):
    def test_identity_by_enumeration(self):
        # Exhaust the two-world eight-action table independently of bitwise identity logic.
        bits = np.array([[(mask >> i) & 1 for i in range(8)] for mask in range(256)])
        for a, b in product(range(256), repeat=2):
            expected = 50 if a and b and not a & b else 0
            values = score(bits[[a, b, b, a]].reshape(2, 2, 8))
            self.assertEqual((values["identity_coarse"], values["identity_fine"]), (expected,) * 2)

    def test_changed_sets_and_changed_optimum(self):
        y = np.zeros((2, 2, 8), dtype=bool)
        self.assertEqual(score(y)["best_coarse"], 0)
        y[0, :, 0] = True
        y[1, :, 1] = True
        self.assertEqual(score(y)["minimax_regret"], 100)
        self.assertEqual(score(y)["common_optima_mask"], 0)
        y[0, :, 1] = True
        self.assertEqual(score(y)["stable"], 0)
        self.assertEqual(score(y)["minimax_regret"], 0)
        self.assertEqual(score(y)["common_optima_mask"], 2)
        y[1, 0, 1] = False
        y[1, 0, 7] = True
        self.assertEqual(score(y)["identity_fine"], 50)
        self.assertEqual(score(y)["identity_coarse"], 0)
        self.assertEqual(score(y)["best_fine"], 50)
        with self.assertRaises(ValueError):
            score(y[:, :, :-1])
        with self.assertRaises(ValueError):
            score(0.1 * y)

    def test_extrema_before_averaging(self):
        # Every option averages 50% at either step. The per-case extrema still differ.
        opposite = [[0, 1], [1, 0]]
        self.assertEqual(net_bounds(opposite, opposite, 5), (-105, 95))
        for cost in (0, 1, 5, 10):
            self.assertEqual(net_bounds([[1], [1]], [[0], [0]], cost), (100-cost, 100-cost))
            self.assertEqual(net_bounds([[0], [0]], [[0], [0]], cost), (-cost, -cost))
        for bad in ([[1], [0]], [[1, 2], [1, 0]], [[0, 0], [1, np.nan]], [[0, 0]]):
            with self.assertRaises(ValueError):
                net_bounds(opposite, bad, 5)

    def test_clock_and_cutoff(self):
        # Probe 6 for 600 ms, 5 for 400 ms, then 3 for 1,400 ms.
        x = dict(tick=np.arange(1, 121), sensors=np.zeros((120, 20)), xy=np.zeros((120, 2)),
                 raw=np.zeros((120, 8, 9)), upright=np.ones(120),
                 cmd=np.array([COMMAND[k] for k in (6,) * 30 + (5,) * 20 + (3,) * 70], np.float32))
        check_trace(x, PROBE, 3, 2)
        with self.assertRaises(ValueError):
            check_trace(x, PROBE, 3, 4)
        cmd = x["cmd"].copy()
        cmd[49] = cmd[50]
        with self.assertRaises(ValueError):
            check_trace(dict(x, cmd=cmd), PROBE, 3, 2)
        public = Public(np.zeros((2, 18, 120, 20)), (180, -70), 25, .05)

        def read(_, commands, packet):
            self.assertEqual(commands, schedule(PROBE))
            if packet is None:
                return np.eye(8)[7]
            self.assertEqual(packet.shape, (50, 20))
            self.assertFalse(np.shares_memory(x["sensors"], packet))
            return np.eye(8)[int(packet[-1, 0])]

        def choose(masked=False):
            return choose_suffix(public, PROBE, x["tick"], x["sensors"], read, masked=masked)

        self.assertEqual(choose(), 0)
        x["sensors"][49, 0] = 3
        self.assertEqual(choose(), 3)
        x["tick"][50:] = -1
        x["sensors"][50:] = np.nan
        self.assertEqual(choose(), 3)
        self.assertEqual(choose(True), 7)

    def test_exposed_diagnostic(self):
        t = report()
        self.assertEqual(len(t), 60)
        self.assertEqual(sum(not r["stable"] for r in t), 22)
        self.assertEqual(sum(r["best_coarse"] != r["best_fine"] for r in t), 9)
        self.assertEqual(sum(r["best_coarse"] == r["best_fine"] == 0 for r in t), 28)
        self.assertTrue(all(r["identity_coarse"] == r["identity_fine"] == r["minimax_regret"] == 0
                            for r in t))
