"""Additional descriptive checks specified after viewing results. No refit."""

import argparse
from pathlib import Path

import numpy as np
from common import FEES, FIT, GOALS, RADII, bank, save
from decision import estimate, evaluate, inputs


def audit(src, out):
    data = bank(src)
    # Independent check of success counts and train-only lookup. No evaluation target is used to fit.
    obs, y, fixed = inputs(data, 0, 7)
    plan = estimate(obs[:FIT], y[:FIT], fixed[:FIT])
    for a in (obs, y, fixed):
        a[FIT:] = 0
    again = estimate(obs[:FIT], y[:FIT], fixed[:FIT])
    for name in plan:
        np.testing.assert_array_equal(plan[name], again[name])
    obs, y, fixed = inputs(data, 0, 7)

    def score(order):
        return evaluate(*(a[FIT:][order] for a in (obs, y, fixed)), plan)

    a = score(slice(None))
    b = score(slice(None, None, -1))
    for name in a:
        np.testing.assert_array_equal(a[name], b[name][::-1])
    with np.load(out / "decisions.npz") as z:
        predictions = z["pred"][:, 1] - z["pred"][:, 0]
        observed = (z["active"][:, :, 1] - z["active"][:, :, 0]).mean(1)
        np.testing.assert_array_equal(a["active"], z["active"][7])
        assert z["active"].shape == (36, 32, 2, len(GOALS), len(RADII))
        assert np.all(z["ceiling"] >= z["known"])
        assert np.all(z["ceiling"] >= z["masked"])
    # Coarsen only the PRE-action difference, using the same fitted continuations.
    # This leaves the underlying controllers and actual outcomes unchanged.
    collapsed = predictions.mean(0)
    rows = []
    for c in FEES:
        obs = observed - c
        full = predictions - c
        coarse = np.broadcast_to(collapsed - c, obs.shape)
        for label, hat in [("full", full), ("goal_radius_only", coarse)]:
            selected = hat > 0
            rows.append(
                dict(
                    fee=c,
                    estimate=label,
                    mae=abs(hat - obs).mean(),
                    max_error=abs(hat - obs).max(),
                    buy=selected.sum(),
                    different_from_full=(selected != (full > 0)).sum(),
                    regret=(np.maximum(0, obs) - selected * obs).mean(),
                    closest_positive=hat[selected].min(),
                    closest_nonpositive=hat[~selected].max(),
                )
            )
    save(out / "coarsening.csv", rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("bank", type=Path)
    p.add_argument("results", type=Path)
    a = p.parse_args()
    audit(a.bank, a.results)
