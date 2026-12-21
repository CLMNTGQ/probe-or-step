"""Small algebraic tests. These fixtures are not simulated robot observations."""

import unittest

import numpy as np
from correction_score import checks, classify, decisions, joint, mask


class DecisionTests(unittest.TestCase):
    def setUp(self):
        # The free direct action succeeds only at low gain. A paid pulse has
        # two different successful continuations. A single bit can separate them.
        self.h = np.zeros((1, 2, 4, 2), dtype=bool)
        self.h[0, 0, 0, 0] = True
        self.h[0, 0, 2, 0] = True
        self.h[0, 1, 2, 1] = True
        self.bit = np.zeros(self.h.shape)
        self.bit[..., 0] = 1
        self.bit[0, 1, 2] = [0, 1]

    def policy(self):
        q = joint(self.h, self.bit)
        return decisions(self.h, self.bit, q, q, [0, 1, 2, 3])

    def test_paid_disjoint(self):
        self.assertEqual(classify(self.h).tolist(), [[2, 0, 4, 0]])
        v = self.policy()
        self.assertEqual(v["allowed"][0], 2)
        self.assertTrue(v["switch"][0] and v["perfect"][0])
        self.assertAlmostEqual(v["access"][0], 0.45)
        self.assertAlmostEqual(v["within_action"][0], 0.50)
        self.assertAlmostEqual(v["reselection"][0], -0.05)

    def test_wait_dominates(self):
        self.h[0, :, 1, 1] = True
        v = self.policy()
        self.assertEqual(v["denied"][0], 1)
        self.assertEqual(v["allowed"][0], 1)
        self.assertFalse(v["perfect"][0])

    def test_shared_has_no_information_value(self):
        self.h[0, 1, 2, 0] = True
        v = self.policy()
        self.assertEqual(classify(self.h)[0, 2], 3)
        self.assertTrue(v["blind"][0])
        self.assertAlmostEqual(v["perfect_access"][0], 0)

    def test_equal_to_fee_or_no_signal(self):
        for p in (0.0, 0.1):
            self.bit[0, 1, 2] = [1 - p, p]
            v = self.policy()
            self.assertEqual(v["allowed"][0], 0)
            self.assertFalse(v["switch"][0])
            self.assertTrue(v["perfect"][0])

    def test_thresholds_and_mask_order(self):
        e = np.array([[0.01, np.deg2rad(10), 0.5], [0.011, 0, 0.7], [0.003, 0.1, 0.49]])
        self.assertEqual(mask(checks(e).all(-1)), "0x1")
        h = np.zeros(81, dtype=bool)
        h[[0, 10, 80]] = True
        self.assertEqual(int(mask(h), 16), (1 << 80) + (1 << 10) + 1)


if __name__ == "__main__":
    unittest.main()
