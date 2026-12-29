import tempfile
import unittest
from pathlib import Path
from statistics import mean

import bits


class BitAudit(unittest.TestCase):
    def test_complete_replay(self):
        with tempfile.TemporaryDirectory() as folder:
            out=Path(folder)/"bits.csv"
            bits.save(out)
            self.assertEqual(out.read_bytes(), (bits.ROOT/"bits.csv").read_bytes())

    def test_single_bit(self):
        self.assertEqual(bits.error(0),.5)
        self.assertAlmostEqual(bits.error(-3.),.15865525393145707)
        self.assertEqual(bits.error(-3.),bits.error(3.))
        rows=list(bits.audit(bits.motions()))
        self.assertEqual(len(rows),12)
        for t, n, err in [(40,45,.491621),(100,55,.297951)]:
            group=[r for r in rows if r["ms"]==t]
            self.assertEqual(sum(r["distinct"] for r in group),n)
            self.assertAlmostEqual(mean(r["mean_bit_error"] for r in group),err,places=6)

    def test_no_outcome_access(self):
        data=bits.motions()
        base=list(bits.audit(data))
        for r in data.values():
            r["late_mm"]="0"
            for k in list(r):
                if k.startswith("x200_") or k=="peak_mm":
                    del r[k]
        other=list(bits.audit(data))
        self.assertEqual(base[:6],other[:6])
        self.assertTrue(all(r["mean_bit_error"]==.5 for r in other[6:]))

    def test_perfect_information(self):
        rows=[r for r in bits.read(bits.DATA/"prices.csv")
              if (r["cap"],r["p"],r["fee_pts"])==("0.6","0.5","5")]
        self.assertEqual(len(rows),30)
        for r in rows:
            self.assertEqual(float(r["wait_free"]),float(r["perfect"]))
            self.assertEqual(float(r["blind"]),float(r["perfect"]))
