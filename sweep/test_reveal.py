"""Exhaustive reduced menus, independent partitions, label swaps and archive controls."""

import unittest

import numpy as np

if __package__:
    from . import reveal as rv
else:
    import reveal as rv


def choices(matrix):
    y = np.zeros((2, 2, 8), bool)
    for (d, w), b in np.ndenumerate(np.asarray(matrix)):
        if b >= 0:
            y[d, w, b] = True
    return y


class Reveal(unittest.TestCase):
    def test_bad_values_and_shape(self):
        for x in [np.ones((4, 8)), np.ones((2, 2, 7)), np.full((2, 2, 8), 0.5),
                  np.full((2, 2, 8), np.nan), np.full((2, 2, 8), 2)]:
            with self.assertRaises(ValueError):
                rv.counts(x)

    def test_constant_and_impossible(self):
        for value in (0, 1):
            s = rv.counts(np.full((2, 2, 8), value))
            for k, v in s.items():
                self.assertEqual(v, value * 4 if k in rv.LEVELS else 0)
        s = rv.counts(choices([[-1, -1], [1, 1]]))
        self.assertEqual(s["none"], 2)
        self.assertEqual(s["gain_both"], 0)

    def test_identical_floors_and_identical_launches(self):
        y = choices([[0, 0], [1, 1]])
        for label, other, data in [("launch", "floor", y), ("floor", "launch", y.transpose(1, 0, 2))]:
            s = rv.counts(data)
            self.assertEqual(s[label], 4)
            self.assertEqual(s[other], 2)
            self.assertEqual(s["interaction"], 0)
            self.assertEqual(s["bit"], 4)

    def test_parity_and_substitution(self):
        s = rv.counts(choices([[0, 1], [1, 0]]))
        self.assertEqual(s["interaction"], 2)
        self.assertEqual(s["bit_over_best_label"], 2)
        self.assertEqual(s["both_over_bit"], 0)
        # One feasible state on each diagonal, with conflicting optima.
        s = rv.counts(choices([[0, -1], [-1, 1]]))
        self.assertEqual(s["interaction"], -1)
        self.assertEqual(s["both"], 2)

    def test_two_actions_cannot_cover_four_distinct_optima(self):
        s = rv.counts(choices([[0, 1], [2, 3]]))
        self.assertEqual(s["both_over_bit"], 2)
        self.assertEqual(s["gain_bit"], 1)

    def test_all_three_action_patterns(self):
        z = (np.arange(4096)[:, None] >> np.arange(12)) & 1
        y = np.zeros((4096, 2, 2, 8), bool)
        y[..., :3] = z.reshape(-1, 2, 2, 3)
        s = rv.counts(y)
        np.testing.assert_array_equal(rv.partition_bound(y), s["bit"])
        for x in [y[:, ::-1], y[:, :, ::-1], y[..., ::-1]]:
            res = rv.counts(x)
            for k in s:
                np.testing.assert_array_equal(s[k], res[k])
        turned = rv.counts(y.swapaxes(1, 2))
        np.testing.assert_array_equal(s["floor"], turned["launch"])
        np.testing.assert_array_equal(s["launch"], turned["floor"])
        np.testing.assert_array_equal(s["interaction"], turned["interaction"])
        np.testing.assert_array_equal(s["gain_both"], s["gain_floor"] + s["launch_given_floor"])
        np.testing.assert_array_equal(s["interaction"], s["floor_given_launch"] - s["gain_floor"])

    def test_conflicting_queries_need_different_partitions(self):
        floor = choices([[0, 1], [0, 1]])
        launch = choices([[0, 0], [1, 1]])
        data = np.stack([floor, launch])[:, None]
        self.assertEqual(rv.partition_bound(data).sum(), 8)
        self.assertEqual(rv.shared_bound(data), 6)

    def test_fee_tie_excluded(self):
        hits = np.zeros((2, 32, 3, 12, 5, 4), int)
        hits[:, :32, 1, 0, 0, 0] = 1  # 25 × 32 / 160 = 5 points
        hits[:, :32, 2, 0, 0, 0] = 1
        hits[:, 0, 2, 0, 1, 0] = 1
        for row in rv.summary({"gain_both": hits}):
            self.assertEqual(row["cells_above_fee"], 1)

    def test_historical_bounds(self):
        y = rv.success_table(rv.bank(rv.ROOT / "bank"))
        s = rv.counts(y)
        with np.load(rv.ROOT / "results/decisions.npz", allow_pickle=False) as saved:
            rv.verify(y, s, saved)
        np.testing.assert_array_equal(s["floor_given_launch"].sum((1, 2, 3, 4, 5)), [1, 88])
        self.assertEqual(len(list(rv.cells(s))), 288)
        # Worked example in the paper. Both labels alone miss the exception.
        row = y[1, 8, 2, 5, 2, 0].reshape(4, 8)
        self.assertEqual([np.flatnonzero(mask).tolist() for mask in row],
                         [[0, 1, 3, 7], [7], [0, 1, 3, 7], [5]])
        self.assertEqual([int(s[k][1, 8, 2, 5, 2, 0]) for k in rv.LEVELS], [3, 3, 3, 4, 4])


if __name__ == "__main__":
    unittest.main()
