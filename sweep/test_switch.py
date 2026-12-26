"""Access, algebra and controlled prediction checks for the historical switch test."""
import unittest
import numpy as np
from switch import ROOT, bank, collect, predict, score, switches


class SwitchTests(unittest.TestCase):
    def setUp(self):
        self.x = np.tile(np.array([1., -1.] * 8)[:, None], (1, 60))
        self.base = np.arange(16).reshape(1, 8, 2) * 1.

    def test_translation(self):
        y = self.base + self.x[:, 0, None, None] * 20
        z = predict(self.x, y, self.x, 6)
        np.testing.assert_allclose(z["translation"], z["full"], atol=1e-10)
        np.testing.assert_allclose(z["response"], z["mean"], atol=1e-10)
        self.assertLess(np.abs(z["full"] - y).max(), .1)

    def test_displacement(self):
        y = np.tile(self.base, (16, 1, 1))
        y[:, 1, 0] += self.x[:, 0] * 20
        z = predict(self.x, y, self.x, 6)
        np.testing.assert_allclose(z["response"], z["full"], atol=1e-10)
        np.testing.assert_allclose(z["translation"], z["mean"], atol=1e-10)
        self.assertLess(np.abs(z["full"] - y).max(), .1)

    def test_null_and_packet_contract(self):
        y = self.base + self.x[:, 0, None, None] * 20
        z = predict(0 * self.x, y, 0 * self.x, 6)
        np.testing.assert_allclose(z["mean"], z["full"])
        with self.assertRaises(ValueError):
            predict(self.x, y, self.x[:, :40], 6)
        with self.assertRaises(ValueError):
            predict(self.x, y, np.zeros((1, 80)), 6)

    def test_binary_boundary(self):
        pos = np.full((2, 8, 2), 500.)
        pos[0, 0], pos[0, 3] = [11., 0.], [10., 0.]
        pos[1] = pos[0]
        pos[1, 0] = [10., 0.]
        bits = switches(pos, np.zeros(20, int), np.full(20, 3))
        self.assertTrue(bits[0, 0])
        self.assertEqual(bits.sum(), 1)

    def test_legal_query(self):
        h = self.x.reshape(4, 2, 2, 60)
        y = np.zeros((4, 2, 2, 8, 2))
        y[:, :, 0, 0, 0] = 100
        y[:, :, 1, 1, 0] = 100
        hit = np.zeros((4, 2, 2, 8, 5, 4), dtype=bool)
        hit[:, :, 0, 1] = True
        hit[:, :, 1, 0] = True
        active = score(h, y, hit, [0, 1], [2, 3], 6)[0]
        self.assertGreater(active["full_bit"].sum(), 0)
        h[3] = 9999.
        y[2:] = 9999.
        hit[2:] = ~hit[2:]
        after = score(h, y, hit, [0, 1], [2, 3], 6)[0]
        np.testing.assert_array_equal(active["full_bit"][:4], after["full_bit"][:4])

    def test_no_evaluation_outcome_in_first_or_second_choice(self):
        z = bank(ROOT / "bank")
        orig, first, _ = collect(z)
        for k in ("xy", "fork_xy", "upright", "fork_up"):
            z[k][16:] = 0.
        changed, first2, _ = collect(z)
        np.testing.assert_array_equal(first, first2)
        for m, n in zip(orig, changed):
            for a, b in zip(m, n):
                np.testing.assert_array_equal(a[0]["full_bit"], b[0]["full_bit"])
                self.assertEqual(b[0]["full"].sum(), 0)


if __name__ == "__main__":
    unittest.main()
