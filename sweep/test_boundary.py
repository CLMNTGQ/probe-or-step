"""Exhaustive oracle and synthetic time-boundary checks, without a robot trial."""

import unittest
from dataclasses import fields

import numpy as np

if __package__:
    from .decision_boundary import DIRECT, HOLD, PROBE, WAIT, Public, choose_prefix, choose_suffix, schedule, score_pair
    from .opportunity import identity_value
else:
    from decision_boundary import DIRECT, HOLD, PROBE, WAIT, Public, choose_prefix, choose_suffix, schedule, score_pair
    from opportunity import identity_value


class Oracle(unittest.TestCase):
    def test_examples(self):
        for left, right, expected in [
            ([], [], 0), ([], [3], 0), ([1], [], 0), (range(8), range(8), 0),
            ([1, 2], [2, 4], 0), ([2], [3], 0.5), ([0, 3], [4, 7], 0.5),
        ]:
            y = np.zeros((2, 8), bool)
            y[0, left] = y[1, right] = True
            self.assertEqual(identity_value(y), expected)

    def test_all_65536_outcomes(self):
        codes = np.arange(1 << 16, dtype=np.uint32)[:, None]
        y = ((codes >> np.arange(16)) & 1).reshape(256, 256, 2, 8)
        # Direct maximization before and after knowing which row is active.
        exact = y.max(-1).mean(-1) - y.mean(-2).max(-1)
        np.testing.assert_array_equal(identity_value(y), exact)
        np.testing.assert_array_equal(identity_value(y[..., ::-1, ::-1]), exact)

    def test_reject_invalid(self):
        for bad in (np.zeros((2, 7)), np.ones((8, 2)), np.full((2, 8), 0.2), np.full((2, 8), np.nan)):
            with self.assertRaises(ValueError):
                identity_value(bad)


class Boundary(unittest.TestCase):
    def setUp(self):
        self.walks = np.zeros((2, 18, 8, 20))
        self.public = Public(self.walks, (180, -70), 10, 0.05)
        self.ticks = np.arange(1, 121)
        self.sensor = np.zeros((120, 20))

    def test_public_inputs_and_first_choice(self):
        self.assertEqual({f.name for f in fields(Public)}, {"libraries", "goal_mm", "radius_mm", "fee"})
        self.walks.fill(3)
        self.assertFalse(self.public.libraries.any())
        self.assertEqual(self.public.prior, (0.5, 0.5))
        gross = np.zeros(10)
        gross[WAIT] = 0.40
        gross[PROBE] = 0.45
        self.assertEqual(choose_prefix(self.public, lambda public: gross), (WAIT, WAIT))
        gross[PROBE] = 0.46
        gross[DIRECT] = gross[WAIT]
        self.assertEqual(choose_prefix(self.public, lambda public: gross), (PROBE, DIRECT))
        with self.assertRaises(TypeError):
            choose_prefix(self.public, lambda public: gross, packet=self.sensor)

    def test_schedules(self):
        self.assertEqual(len({schedule(i) for i in range(10)}), 10)
        self.assertEqual(schedule(DIRECT), (6,) * 50)
        self.assertEqual(schedule(PROBE), (6,) * 30 + (5,) * 20)
        self.assertEqual(schedule(WAIT), (6,) * 30 + (HOLD,) * 20)
        with self.assertRaises(ValueError):
            schedule(-1)

    def test_tick_50_matters_and_tick_60_does_not(self):
        def read(public, commands, packet):
            self.assertEqual(commands, schedule(PROBE))
            if packet is None:
                return np.eye(8)[7]
            self.assertEqual(packet.shape, (50, 20))
            self.assertIsNone(packet.base)
            self.assertFalse(packet.flags.writeable)
            return np.eye(8)[int(packet.any())]

        def run(masked=False):
            first, _ = choose_prefix(self.public, lambda public: np.eye(10)[PROBE])
            return first, choose_suffix(self.public, first, self.ticks, self.sensor, read, masked=masked)

        def leaky():
            # Historical collector is valid at 60 ticks but invalid at tick 50.
            return int(self.sensor[[39, 49, 59]].any())

        self.assertEqual(run(), (PROBE, 0))
        self.assertEqual(leaky(), 0)
        self.sensor[50:] = 1  # Mutate every post-cutoff value.
        self.assertEqual(run(), (PROBE, 0))
        self.assertEqual(leaky(), 1)
        self.sensor[50:] = np.nan  # Even value checks must respect the cutoff.
        self.sensor[49, -1] = 1
        self.assertEqual(run(), (PROBE, 1))
        self.assertEqual(run(True), (PROBE, 7))
        self.sensor[:50] = np.nan
        self.assertEqual(run(True), (PROBE, 7))
        with self.assertRaises(ValueError):
            run(False)

    def test_missing_and_shifted_inputs(self):
        for times, x in [(self.ticks + 1, self.sensor), (self.ticks[:49], self.sensor[:49]),
                         (self.ticks, self.sensor[:, :-1]), (self.ticks[:60], self.sensor[:60])]:
            with self.assertRaises(ValueError):
                choose_suffix(self.public, WAIT, times, x, lambda *_: np.zeros(8), masked=False)
        self.assertEqual(choose_suffix(self.public, DIRECT, self.ticks[:50], self.sensor[:50],
                                      lambda *_: np.zeros(8), masked=False), 0)

    def test_excess_can_be_positive_when_both_packets_hurt(self):
        a, m = np.zeros(10), np.zeros(10)
        a[PROBE], m[PROBE] = 0.5, 0.6
        a[WAIT], m[WAIT] = 0.4, 0.7
        a[DIRECT] = 1.0  # Do not silently reselect B using the test outcomes.
        r = score_pair(a, m, WAIT, 0.05)
        self.assertLess(r["probe_packet"], 0)
        self.assertLess(r["free_packet"], 0)
        self.assertAlmostEqual(r["excess"], 0.2)
        self.assertAlmostEqual(r["masked_net"], -0.15)
        self.assertAlmostEqual(r["net"], 0.05)
        self.assertAlmostEqual(r["net"], r["masked_motion"] + r["excess"] - 0.05)
        self.assertAlmostEqual(r["vs_direct"], -0.55)
        with self.assertRaises(ValueError):
            score_pair(a, m, PROBE, 0.05)


if __name__ == "__main__":
    unittest.main()
