"""Small exact controls for the L0 radius audit. No simulator or random numbers."""

import unittest
import numpy as np

if __package__:
    from .radius import bounds, inside, peak, verify_sets
else:
    from radius import bounds, inside, peak, verify_sets


class Radius(unittest.TestCase):
    def setUp(self):
        self.e = np.full((2, 2, 8), np.inf)
        self.e[:, 0, 0] = (2, 4)
        self.e[:, 1, 1] = (3, 5)
        self.e[:, 0, 1] = (11, 12)

    def test_persistent_and_endpoints(self):
        lo, same, hi = bounds(self.e)
        self.assertEqual((lo, same, hi), (5, 5, 11))
        self.assertTrue(inside(same, hi, 5))
        self.assertFalse(inside(same, hi, 11))
        self.assertTrue(inside(same, hi, 6, 1))
        self.assertFalse(inside(same, hi, 10, 1))
        verify_sets(self.e)

    def test_changed_suffix_across_draws(self):
        self.e[1, 0, 0] = np.inf
        self.e[1, 0, 3] = 2
        lo, same, hi = bounds(self.e)
        self.assertTrue(inside(lo, hi, 10))
        self.assertFalse(inside(same, hi, 10))
        self.assertEqual((lo, same, hi), (5, 12, 11))
        verify_sets(self.e)

    def test_identical_and_unreachable_worlds(self):
        for other in (self.e[:, 0], np.full((2, 8), np.inf)):
            e = self.e.copy()
            e[:, 1] = other
            lo, same, hi = bounds(e)
            self.assertGreaterEqual(lo, hi)
            self.assertGreaterEqual(same, hi)
            verify_sets(e)

    def test_two_successful_draws_without_radius_in_common(self):
        self.e[1, 1, 1] = 11
        lo, _, hi = bounds(self.e)
        self.assertEqual(lo, hi)
        self.assertFalse(inside(lo, hi, 11))
        verify_sets(self.e)

    def test_tied_sweep_and_unbounded_interval(self):
        left = np.array([3, 4, 4, 4, 7, np.inf])
        right = np.array([4, 6, 5, 4, np.inf, np.inf])
        self.assertEqual(peak(left, right), 2)
        self.assertEqual(peak(right, left), 0)

    def test_all_two_suffix_binary_patterns(self):
        # Exhaustively enumerate pass/fail for two draws × two worlds × two actions.
        e = np.full((256, 2, 2, 8), np.inf)
        bits = ((np.arange(256)[:, None] >> np.arange(8)) & 1).reshape(256, 2, 2, 2)
        e[..., :2] = np.where(bits, 9.5, 10.5)
        verify_sets(e)
        lo, same, hi = bounds(e)
        self.assertEqual(peak(lo, hi), 4)      # Each draw admits two opposite assignments.
        self.assertEqual(peak(same, hi), 2)    # Both draws must agree on the assignment.

    def test_no_negative_or_missing_distances(self):
        for value in (np.nan, -1):
            self.e[0, 0, 0] = value
            with self.assertRaises(ValueError):
                bounds(self.e)


if __name__ == "__main__":
    unittest.main()
