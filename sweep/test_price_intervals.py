"""Recompute decision windows from raw trajectories and exact rational inequalities."""
import csv
from fractions import Fraction
import unittest

import numpy as np

from common import ARMS, FIT, GOALS, RADII, ROOT, bank
from decision_boundary import Public, choose_prefix, choose_suffix, schedule
from price_intervals import PRICES, UNIT, contains, limits
from test_menu import replay


def rows(name):
    with (ROOT / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))


def archived(name):
    return rows("price_intervals/" + name)


def fraction(v):
    return Fraction(int(v), 16384)


def query(r):
    return tuple(r[k] for k in ("load_g", "tile", "goal", "radius_mm"))


def independent_shuffle(raw, l, k, sub):
    """Estimate the switch probability by augmented least squares from the public input."""
    arm = ARMS.index(2)

    def paired(name):
        return raw[name][:, l][:, :, [0, k]].astype(float)

    x = paired("bit_input")[..., arm, :].reshape(48, 4, 60)
    xy = paired("fork_xy")[..., arm, :, :].reshape(48, 4, 8, 2) * 1000
    upright = paired("fork_up")[..., arm, :].reshape(48, 4, 8)

    def success(position, vertical):
        square = ((position[..., None, :] - GOALS)**2).sum(-1)
        return ((square[..., None] <= np.square(RADII)) & (vertical[..., None, None] >= .5)
                ).reshape(-1, 8, 20)

    fit = x[:FIT].reshape(-1, 60)
    center, sd = fit.mean(0), np.maximum(1e-8, fit.std(0))
    train = (fit - center)/sd
    target = xy[:FIT].reshape(-1, 16)
    design = np.vstack((train, np.eye(60) * np.sqrt(3)))
    labels = np.vstack((target - target.mean(0), np.zeros((60, 16))))
    coeff = np.linalg.lstsq(design, labels, rcond=None)[0]
    estimate = (x[sub].reshape(-1, 60) - center)/sd @ coeff + target.mean(0)
    pred = success(estimate.reshape(-1, 8, 2), np.ones((len(estimate), 8)))
    y = success(xy[:FIT], upright[:FIT])
    held = success(xy[sub], upright[sub])
    mean = []
    for q in range(20):
        a = y[:, :, q].sum(0).argmax()
        rescue = y[~y[:, a, q], :, q].sum(0)
        b = rescue.argmax() if rescue.any() else a
        count = np.count_nonzero(pred[:, b, q] & ~pred[:, a, q])
        # Exact expected success under a uniformly permuted decision vector.
        n = len(held)
        successes = count * held[:, b, q].sum() + (n - count) * held[:, a, q].sum()
        mean.append(successes / (n*n))
    return np.array(mean)


class IntervalAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = bank(ROOT / "bank")
        cls.gross = archived("gross")

    def test_every_gross_score(self):
        for s, (l, k) in enumerate(np.ndindex(3, 12)):
            for name, ids in (("pool", range(16, 48)), ("first", range(16, 32)),
                              ("second", range(32, 48))):
                scores = replay(self.raw, l, k, list(range(FIT)), list(ids))
                shuffled = independent_shuffle(self.raw, l, k, list(ids))
                rebuilt = np.vstack((scores[[0, 1, 2, 4]], shuffled))
                saved = [[float(fraction(r[name + "_" + option]))
                          for r in self.gross[20*s:20*(s+1)]]
                         for option in ("fixed", "forward", "full", "mask", "shuffle")]
                np.testing.assert_array_equal(rebuilt, saved)

    def test_policy_at_all_original_prices(self):
        for price in PRICES:
            previous = [r for r in rows("switch/menu_queries") if float(r["fee_pts"]) == price]
            for r, old in zip(self.gross, previous, strict=True):
                self.assertEqual(query(r), query(old))
                self.assertEqual(r["free"], old["free"])
                cutoff = 100 * fraction(r["cutoff"])
                self.assertAlmostEqual(float(cutoff-price), float(old["predicted_advantage_pts"]))
                self.assertEqual(int(old["choice"]), 2 if price < cutoff else int(r["free"]))

    def test_exact_limits_and_selection(self):
        self.assertEqual(len(set(map(query, self.gross))), 720)
        for comparator in ("fitted", "oracle", "joint"):
            for r, row in zip(self.gross, archived(comparator), strict=True):
                self.assertEqual(query(r), query(row))
                self.assertEqual(r["cutoff"], row["cutoff"])
                for scope, blocks in (("pool", ["pool"]), ("both", ["first", "second"])):
                    lo, hi = Fraction(0), Fraction(1)
                    for block in blocks:
                        def u(option):
                            return fraction(r[block + "_" + option])
                        free = [u("fixed"), u("forward")]
                        comparisons = {"fitted": [free[int(r["free"])]], "oracle": [max(free)],
                                       "joint": [max(free), free[int(r["free"])]]}
                        for base in comparisons[comparator]:
                            lo = max(lo, u("mask") - base, u("shuffle") - base)
                            hi = min(hi, u("full") - base)
                    self.assertEqual(lo, fraction(row[scope + "_lo"]))
                    self.assertEqual(hi, fraction(row[scope + "_hi"]))
                    self.assertEqual(min(hi, fraction(r["cutoff"])), fraction(row[scope + "_selected_hi"]))

    def test_summaries_and_grid(self):
        for r in archived("summary") + archived("grid"):
            contexts = archived(r["free"])
            selected = r["subset"] == "selected"
            prefix = r["scope"] + "_"
            if "fee_pts" in r and selected:
                contexts = [x for x in contexts if 100*fraction(x["cutoff"]) > int(r["fee_pts"])]
            self.assertEqual(len(contexts), int(r["queries"]))
            pairs = [(fraction(v[prefix+"lo"]), fraction(v[prefix+("selected_hi" if selected else "hi")]))
                     for v in contexts]
            if "fee_pts" in r:
                check = [a <= Fraction(r["fee_pts"])/100 < b for a, b in pairs]
                self.assertEqual(sum(check), int(r["wins"]))
            else:
                check = [a < b for a, b in pairs]
                self.assertEqual(sum(check), int(r["nonempty"]))
                self.assertEqual(sum(a < b and a <= Fraction(1, 10) for a, b in pairs),
                                 int(r["in_0_10"]))
                self.assertEqual(sum(a == b for a, b in pairs), int(r["tied"]))
                self.assertEqual(sum(a > b for a, b in pairs), int(r["inverted"]))
                widths = [max(0, b - a) for a, b in pairs]
                self.assertAlmostEqual(float(100*max(widths)), float(r["max_width_pts"]))
                self.assertAlmostEqual(float(100*sum(widths)/len(widths)), float(r["mean_width_pts"]))
            self.assertEqual(len({x["goal"] for x, win in zip(contexts, check) if win}), int(r["goals"]))

    def test_inclusive_lower_and_exclusive_upper_bounds(self):
        lo, hi = limits(np.array([[UNIT, UNIT//4, 0], [UNIT//2, 0, UNIT//4]]))
        self.assertTrue(contains(lo, hi, 25))
        self.assertFalse(contains(lo, hi, 50))
        self.assertFalse(contains(lo, lo, 25))
        self.assertFalse(contains(hi, lo, 25))
        lo, hi = limits(np.array([[1, -3, -1]]))
        self.assertTrue(contains(lo, hi, 0))

    def test_identity_across_blocks(self):
        totals = archived("identity_summary")
        for arm, prefix in enumerate(ARMS):
            reports = [r for r in archived("identity") if int(r["prefix"]) == prefix]
            self.assertEqual(len(reports), 720)
            block = []
            for l, k in np.ndindex(3, 12):
                coords = self.raw["fork_xy"][FIT:, l][:, :, [0, k], arm].astype(float)*1000
                up = self.raw["fork_up"][FIT:, l][:, :, [0, k], arm]
                squared = ((coords[..., None, :] - GOALS)**2).sum(-1)
                wins = (squared[..., None] <= np.square(RADII)) & (up[..., None, None] >= .5)
                # A nonzero binary value needs two viable worlds and no shared correction.
                disjoint = wins.any(3).all(2) & ~wins.all(2).any(2)
                block.append(disjoint.reshape(2, 32, 20).sum(1))
            table = np.concatenate(block, axis=1)
            np.testing.assert_array_equal(table, [[int(r[j]) for r in reports] for j in ("first", "second")])
            for row in [r for r in totals if int(r["prefix"]) == prefix]:
                fee = int(row["fee_pts"])
                self.assertEqual(table.sum(), int(row["disjoint"]))
                self.assertEqual((50*table.sum(0) > 64*fee).sum(), int(row["pooled"]))
                self.assertEqual((50*table.min(0) > 32*fee).sum(), int(row["both"]))


class FuturePacketAudit(unittest.TestCase):
    def test_access_at_1000_ms_across_all_prefixes(self):
        public = Public(np.zeros((2, 18, 8, 20)), (180, -70), 10, .05)
        for option in range(10):
            ticks = np.arange(1, 121)
            data = np.arange(2400, dtype=float).reshape(120, 20)
            expected = data[:50].copy()

            def read(context, commands, packet):
                self.assertIs(context, public)
                self.assertEqual(commands, schedule(option))
                if packet is None:
                    return np.eye(8)[7]
                self.assertFalse(np.shares_memory(data, packet))
                self.assertFalse(packet.flags.writeable)
                np.testing.assert_array_equal(packet, expected)
                return np.eye(8)[option % 7]

            def decision():
                choice, _ = choose_prefix(public, lambda context: np.eye(10)[option])
                return choice, choose_suffix(public, choice, ticks, data, read, masked=False)

            self.assertEqual(decision(), (option, option % 7))
            data[50:] = np.nan
            ticks[50:] = -1
            self.assertEqual(decision(), (option, option % 7))
            ticks[49] = 51
            with self.assertRaises(ValueError):
                decision()
            for malformed in (np.zeros((50, 21)), np.zeros((60, 20)), np.zeros((3, 20))):
                with self.assertRaises(ValueError):
                    choose_suffix(public, option, np.arange(1, len(malformed)+1), malformed, read, masked=False)
            self.assertEqual(choose_suffix(public, option, None, None, read, masked=True), 7)
