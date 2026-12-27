"""When does the packet make an otherwise unprofitable arc worth its fee?"""
import argparse
from pathlib import Path

import numpy as np

from common import FEES, FIT, LOADS, RADII, ROOT, bank, save
from decision import inputs
from menu import ARC, DIRECT, FIXED, MASK_P, SHUFFLE_P, apply, choose, collect, take


def flips(full, control):
    """Treat numerical ties within 1e-12 in success probability as free."""
    paid = full > 1e-12
    other = control > 1e-12
    return paid & ~other, other & ~paid


def outcomes(raw, start):
    block = []
    for l, k in np.ndindex(3, 12):
        xy = raw["fork_xy"][:, l][:, :, [0, k]].astype(float) * 1000
        block.append(apply(xy, *inputs(raw, l, k), np.arange(FIT),
                           np.arange(start, start + 16)).mean(1))
    return np.stack(block, 1)


def gains(data, free, fee, oracle):
    base = np.maximum(data[FIXED], data[DIRECT]) if oracle else take(data[:3], free)
    return data[[ARC, MASK_P, SHUFFLE_P]] - base[None] - fee


def analyze(pred, data):
    # Rows are pooled, first 16, second 16. The shuffle rate is local to each row.
    assert data.shape == (3, 6, 36, 20) and np.isfinite(data).all()
    np.testing.assert_allclose(data[0, :5], data[1:, :5].mean(0))
    counts, changes = [], []
    free = (pred[DIRECT] > pred[FIXED]).astype(int)
    targets = np.tile(np.arange(20) // 4, (36, 1))
    for fee in FEES:
        paid = choose(pred[:3], fee) == ARC
        for oracle in (False, True):
            net = np.stack([gains(d, free, fee, oracle) for d in data])
            for i, control in enumerate(("masked", "shuffled"), start=1):
                info = dict(fee_pts=100*fee, free="oracle" if oracle else "fitted", control=control)
                wins, losses = flips(net[:, 0], net[:, i])
                for subset, keep in [("all", np.ones_like(paid)), ("selected", paid)]:
                    for label, flag in [("gain", wins), ("loss", losses)]:
                        repeat = keep & flag[1] & flag[2]
                        counts.append(dict(**info, subset=subset, direction=label, n=keep.sum(),
                            pooled=(flag[0] & keep).sum(), first=(flag[1] & keep).sum(),
                            second=(flag[2] & keep).sum(), both=repeat.sum(),
                            goals_pooled=len(np.unique(targets[flag[0] & keep])),
                            goals_both=len(np.unique(targets[repeat]))))
                for s, q in np.argwhere((wins | losses).any(0)):
                    changes.append(dict(**info, load_g=LOADS[s//12], tile=s%12, goal=q//4,
                        radius_mm=RADII[q%4], selected=int(paid[s,q]),
                        **{label + "_" + rule: 100*net[row, j, s, q]
                           for row, label in enumerate(("pooled", "first", "second"))
                           for rule, j in (("full", 0), ("control", i))}))
    return counts, changes


def run(out):
    raw = bank(ROOT / "bank")
    pred, obs = collect(raw)
    values = np.stack([obs.mean(1), outcomes(raw, FIT), outcomes(raw, FIT + 16)])
    rows, detail = analyze(pred, values)
    out.mkdir(exist_ok=True, parents=True)
    save(out / "counts.csv", rows)
    save(out / "changes.csv", detail)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out", type=Path)
    run(cli.parse_args().out)
