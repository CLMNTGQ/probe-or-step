"""Public-choice isolation, empirical ceilings and an independent initial-policy replay."""
import csv
import unittest
from itertools import permutations

import numpy as np

from common import ARMS, FEES, FIT, GOALS, RADII, ROOT, bank
from menu import choose, collect, score
from attribution import evaluate


def replay(raw, load, tile, fit, test):
    """Build the training tables directly. Solve endpoint ridge by augmented least squares."""
    def read(name):
        return raw[name][:, load][:, :, [0, tile]].astype(float)

    def valid(xy, up):
        squares = ((xy[..., None, :] - GOALS) ** 2).sum(-1)
        return ((squares[..., None] <= np.square(RADII)) & (up[..., None, None] >= .5)
                ).reshape(*up.shape, 20)

    def act(y, idx):
        return y[..., idx, np.arange(20)]

    continuous = valid(1000 * read("xy"), read("upright"))
    best = continuous[fit].sum((0, 1, 2)).argmax(0)
    fixed = act(continuous[test], best).mean((0, 1, 2))
    hits, masked = [], []
    for arm in range(len(ARMS)):
        features = read("bit_input")[..., arm, :]
        xf = features[fit].reshape(-1, 60)
        xt = features[test].reshape(-1, 60)
        scale = np.maximum(1e-8, xf.std(0))
        xt, xf = (xt - xf.mean(0)) / scale, (xf - xf.mean(0)) / scale
        xy = 1000 * read("fork_xy")[..., arm, :, :]
        y = valid(xy, read("fork_up")[..., arm, :])
        training = y[fit].reshape(-1, 8, 20)
        a = training.sum(0).argmax(0)
        extra = (training & ~act(training, a)[:, None]).sum(0)
        b = np.where(extra.max(0), extra.argmax(0), a)
        truth = xy[fit].reshape(-1, 16)
        # 60 * 0.05 = 3 when features are standardized without width scaling.
        lhs = np.vstack([xf, np.eye(60) * np.sqrt(3)])
        rhs = np.vstack([truth - truth.mean(0), np.zeros((60, 16))])
        estimate = xt @ np.linalg.lstsq(lhs, rhs, rcond=None)[0] + truth.mean(0)
        inside = valid(estimate.reshape(-1, 8, 2), np.ones((len(xt), 8)))
        decision = np.where(act(inside, b) & ~act(inside, a), b, a)
        outcome = y[test].reshape(-1, 8, 20)
        hits.append(outcome[np.arange(len(xt))[:, None], decision, np.arange(20)].mean(0))
        masked.append(act(outcome, a).mean(0))
    return np.stack([fixed, *hits, *masked])


class MenuTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = bank(ROOT / "bank")
        cls.fitted, cls.held = collect(cls.raw)

    def test_all_initial_decisions(self):
        fit = list(range(FIT))
        for s, (load, tile) in enumerate(np.ndindex(3, 12)):
            folds = [replay(self.raw, load, tile, [i for i in fit if i != f], [f]) for f in fit]
            np.testing.assert_array_equal(np.mean(folds, axis=0), self.fitted[:, s])
            actual = replay(self.raw, load, tile, fit, list(range(FIT, 48)))
            np.testing.assert_array_equal(actual, self.held[:5, :, s].mean(1))

    def test_first_choice_cannot_use_evaluation_data(self):
        z = {k: v.copy() for k, v in self.raw.items()}
        for k in ("xy", "fork_xy", "upright", "fork_up", "bit_input"):
            z[k][FIT:] = 0.
        f, y = collect(z)
        np.testing.assert_array_equal(f, self.fitted)
        self.assertFalse(y.any())

    def test_ties_and_prices(self):
        pred = np.array([[.25, 0., 0.], [.25, .25, 0.], [.5, .5, .5]])
        np.testing.assert_array_equal(choose(pred, .25), [0, 1, 2])
        np.testing.assert_array_equal(choose(pred, 0), [2, 2, 2])
        with self.assertRaises(ValueError):
            choose(np.ones((4, 20)), 0)

    def test_archived_endpoints_and_arithmetic(self):
        with (ROOT / "results/contexts.csv").open() as f:
            rows = list(csv.DictReader(f))
        raw = self.held.mean(1).reshape(6, -1)
        for i, field in [(0, "fixed"), (3, "masked_direct"), (4, "masked_probe")]:
            np.testing.assert_array_equal(raw[i], [float(r[field]) for r in rows])
        for i, field in [(1, "paired_ceiling_direct"), (2, "paired_ceiling_probe")]:
            self.assertTrue(np.all(raw[i] <= [float(r[field]) for r in rows]))
        for fee in FEES:
            policies, details, effects = score(self.fitted, self.held, fee)
            for record in policies:
                self.assertEqual(sum(record[k] for k in ("fixed", "forward", "arc")), 720)
                self.assertGreaterEqual(record["regret_pts"], -1e-12)
            self.assertEqual(len(details), 720)
            self.assertAlmostEqual(policies[0]["observed_pts"] - policies[1]["observed_pts"],
                                   100 * effects["vs_mask_arc_reselected"].mean())
            self.assertAlmostEqual(np.mean([r["net_pts"] for r in details]),
                                   policies[0]["observed_pts"])

    def test_exact_conditional_swaps(self):
        bit = np.array([0,1,1,0,1,0,0,0.]).reshape(2,2,2,1)
        gain = np.array([1,-1,1,0,1,0,-1,0.]).reshape(2,2,2,1)
        w = np.array([[.5,.5], [1.,0.], [.25,.75]])
        result = evaluate(bit, gain, w)
        for axis, key in [(1,"launch_matching"),(2,"floor_matching")]:
            draws = np.array([np.take(bit, perm, axis=axis) for perm in permutations(range(2))])
            exact = (gain * (bit-draws.mean(0))).mean((1,2,3))
            np.testing.assert_allclose(result[key], 100*(w @ exact))
        obs = bit.reshape(2,-1).mean(1)
        response = gain.reshape(2,-1).mean(1)
        np.testing.assert_allclose(result["independent"], 100*(w @ obs)*(w @ response))
        repeated = np.repeat(bit[:, :, :1], 2, axis=2)
        np.testing.assert_array_equal(evaluate(repeated, gain, w)["floor_matching"], 0)


if __name__ == "__main__":
    unittest.main()
