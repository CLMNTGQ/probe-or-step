"""Test break-even direction, censoring of matched scores and block replication."""
import csv
import unittest

import numpy as np

from break_even import ROOT, analyze, flips, gains


def read(name):
    with (ROOT / name).open() as f:
        return list(csv.DictReader(f))


class BreakEvenTests(unittest.TestCase):
    def test_ties_and_cost(self):
        pos, neg = flips(np.array([1., 0, 0, 1.e-16]), np.array([0., 1, 0, 0]))
        self.assertEqual(pos.tolist(), [True, False, False, False])
        self.assertEqual(neg.tolist(), [False, True, False, False])
        data = np.array([.5, .6, .7, .2, .5, .4])[:, None, None]
        free = np.zeros((1, 1), dtype=int)
        np.testing.assert_allclose(gains(data, free, .1, False).ravel(), [.1, -.1, -.2])
        np.testing.assert_allclose(gains(data, free, .1, True).ravel(), [0, -.2, -.3], atol=1e-12)

    def test_repeated_gain_and_rejected_options(self):
        pred = np.zeros((5, 36, 20))
        pred[2, 0, 0] = 1
        obs = np.zeros((3, 6, 36, 20))
        obs[:, 2, :2, 0] = 1
        counts, examples = analyze(pred, obs)
        for row in counts:
            n = (1 if row["subset"] == "selected" else 2) if row["direction"] == "gain" else 0
            self.assertEqual(row["pooled"], n)
            self.assertEqual(row["both"], n)
        self.assertEqual(set(x["selected"] for x in examples), {0, 1})

    def test_selections_against_original_menu(self):
        previous = read("switch/menu_queries.csv")
        counts = read("break_even/counts.csv")
        self.assertEqual(len(counts), 64)
        for r in counts:
            if r["free"] != "fitted" or r["control"] != "masked" or r["subset"] != "selected":
                continue
            paid = [v for v in previous if v["fee_pts"] == r["fee_pts"] and v["choice"] == "2"]
            self.assertEqual(len(paid), int(r["n"]))
            positive = 0
            for v in paid:
                full = float(v["net_pts"]) > float(v["free_pts"])
                masked = float(v["same_choice_arc_masked_pts"]) > float(v["free_pts"])
                positive += (full and not masked) if r["direction"] == "gain" else (masked and not full)
            self.assertEqual(positive, int(r["pooled"]))

    def test_all_changed_queries(self):
        cases = read("break_even/changes.csv")
        for r in read("break_even/counts.csv"):
            subset = [v for v in cases if all(v[k] == r[k] for k in ("fee_pts", "free", "control"))
                      and (r["subset"] == "all" or int(v["selected"]))]
            def match(v, block):
                full = float(v[block+"_full"]) > 0
                control = float(v[block+"_control"]) > 0
                return full != control and full == (r["direction"] == "gain")
            for column in ("pooled", "first", "second"):
                self.assertEqual(sum(match(v, column) for v in subset), int(r[column]))
            self.assertEqual(sum(match(v, "first") and match(v, "second") for v in subset), int(r["both"]))
