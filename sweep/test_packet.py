"""Finite-menu tests for the exception predictor and public first-choice rule."""
import unittest
import numpy as np
from packet import bank, evaluate_grid, fit, ROOT, score_one


class PacketTests(unittest.TestCase):
    def setUp(self):
        self.x = np.zeros((2, 2, 2, 60))
        self.x[:, 1, :, 0] = 2.
        self.y = np.zeros((2, 2, 2, 8, 5, 4), dtype=bool)
        self.y[:, 0, :, 3] = True
        self.y[:, 1, :, 4] = True

    def test_exact_fallback(self):
        s = score_one([0], [1], self.x, self.y)
        for key, n in {"active": 1, "oracle": 1, "masked": .5, "shuffle": .5,
                       "switch": .5, "improve": .5, "harm": 0}.items():
            np.testing.assert_array_equal(s[key], n)

    def test_tied_neighbors_and_identical_observations(self):
        first, second, call = fit(self.x, self.y)
        np.testing.assert_array_equal(first, 3)
        np.testing.assert_array_equal(second, 4)
        np.testing.assert_array_equal(call(np.ones((2, 60))), False)
        self.x.fill(0.)
        np.testing.assert_array_equal(fit(self.x, self.y)[2](self.x), False)
        with self.assertRaises(ValueError):
            call(np.zeros((1, 61)))

    def test_no_exception(self):
        self.y[:, :, :, 3] = True
        a, b, call = fit(self.x, self.y)
        np.testing.assert_array_equal(a, b)
        self.assertFalse(call(self.x).any())

    def test_local_query(self):
        call = fit(self.x[:1], self.y[:1])[2]
        before = call(self.x[1])
        self.x[1, 0] = 99
        self.y[1] = ~self.y[1]
        after = fit(self.x[:1], self.y[:1])[2](self.x[1])
        np.testing.assert_array_equal(before[2:], after[2:])

    def test_no_future_selection(self):
        z = bank(ROOT / "bank")
        s, pred, _ = evaluate_grid(z)
        z["fork_xy"][16:] = 9999.
        z["fork_up"][16:] = 0.
        # Preserve the archive identity for uninterrupted suffixes.
        z["xy"][16:] = 9999.
        z["upright"][16:] = 0.
        s2, pred2, _ = evaluate_grid(z)
        np.testing.assert_array_equal(pred, pred2)
        np.testing.assert_array_equal(s["switch"], s2["switch"])
        self.assertEqual(int(4*s["improve"][1].sum()), 76)
        self.assertEqual(int(4*s["harm"][1].sum()), 82)
        self.assertFalse(s2["active"].any())


if __name__ == "__main__":
    unittest.main()
