"""Post hoc all-pair check. Rebuild the endpoint rule directly by SVD, without switch.py."""
import argparse
import csv
from itertools import combinations
from pathlib import Path
import numpy as np
from common import ARMS, FIT, GOALS, RADII, ROOT, bank, bootstrap, save


def errors(e):
    mid = e.mean(axis=1, keepdims=True)
    total = (e ** 2).mean((1, 2))
    common = (mid ** 2).mean((1, 2))
    gaps = np.stack([e[:, i] - e[:, j] for i, j in combinations(range(8), 2)], axis=1)
    pairs = (gaps ** 2).mean((1, 2))
    np.testing.assert_allclose(total, common + (7 / 16) * pairs, atol=1e-10)
    return np.stack((total, common, total - common, pairs), axis=1)


def audit(z, arm):
    eps, wins = [], []
    for load, tile in np.ndindex(3, 12):
        def read(name):
            a = z[name][:, load].astype(float)
            return np.stack([a[:, :, k, arm] for k in (0, tile)], axis=2).reshape(
                len(a)*4, *a.shape[4:])

        x, y = read("bit_input"), 1000 * read("fork_xy")
        n = 4 * FIT
        mean = y[:n].mean(0)
        x = (x - x[:n].mean(0)) / np.maximum(1e-8, x[:n].std(0))
        u, s, vt = np.linalg.svd(x[:n], full_matrices=False)
        # Without width normalization the equivalent coefficient penalty is 60 * .05.
        w = (x[n:] @ vt.T * (s / (s*s + 3.))) @ u.T
        full = mean + np.tensordot(w, y[:n] - mean, axes=(1, 0))
        shared = mean + (full - mean).mean(axis=1, keepdims=True)
        eps.append(np.stack([errors(pred - y[n:]) for pred in (mean, full)]))
        dist = np.linalg.norm(y[:, :, None] - GOALS, axis=-1)
        aligned = read("fork_up") >= .5
        choices = []
        for g, r in np.ndindex(5, 4):
            good = (dist[:, :, g] <= RADII[r]) & aligned
            first = good[:n].sum(0).argmax()
            extra = good[:n][~good[:n, first]].sum(0)
            second = extra.argmax() if extra.max() > 0 else first

            def choose(pred):
                d = np.linalg.norm(pred[:, [first, second]] - GOALS[g], axis=-1)
                return (d[:, 0] > RADII[r]) & (d[:, 1] <= RADII[r])

            a, b = good[n:, first], good[n:, second]
            bit, common_bit = choose(full), choose(shared)
            choices.append(np.stack((a, bit, np.where(bit, b, a), common_bit,
                                     np.where(common_bit, b, a)), axis=1).astype(int))
        wins.append(np.stack(choices, axis=1))
    # models × states × settings × metrics, states × settings × goal × radius × results
    return np.stack(eps, axis=2), np.stack(wins, axis=1).reshape(128, 36, 5, 4, 5)


def contrast(x, resamples):
    means = x.reshape(32, -1).mean(1)
    lo, hi = np.quantile(resamples @ means, [.025, .975])
    return means.mean(), lo, hi


def run(out):
    z, weights = bank(ROOT / "bank"), bootstrap()
    with (out / "outcomes.csv").open() as f:
        historical = {int(r["prefix"]): r for r in csv.DictReader(f) if r["method"] == "full"}
    comparison, groups = [], []
    for j, arm in enumerate(ARMS):
        mse, wins = audit(z, j)
        for k, metric in enumerate(("all_xy", "common", "centered", "all_pairs")):
            base, full = mse[..., k]
            estimate, lo, hi = contrast(base - full, weights)
            comparison.append(dict(prefix=arm, metric=metric, mean_rmse_mm=np.sqrt(base.mean()),
                                   full_rmse_mm=np.sqrt(full.mean()), gain_mm2=estimate,
                                   low=lo, high=hi))
        for g in (None, *range(5)):
            selected = wins if g is None else wins[:, :, g]
            m, bit, active, common_bit, shared = np.moveaxis(selected, -1, 0)
            for name, changes, values, ref in [("full", bit, active, m),
                                                ("shared", common_bit, shared, m),
                                                ("full_vs_shared", bit != common_bit, active, shared)]:
                delta = values - ref
                by_family = delta.reshape(32, -1).sum(1)
                gain, lo, hi = contrast(100 * delta, weights)
                rows = dict(prefix=arm, goal="all" if g is None else g, method=name,
                            cases=values.size, different_choices=changes.sum(),
                            successes=values.sum(), rescued=(delta == 1).sum(),
                            spoiled=(delta == -1).sum(), gain_pts=gain, low=lo, high=hi,
                            families_up=(by_family > 0).sum(), families_down=(by_family < 0).sum(),
                            families_equal=(by_family == 0).sum())
                if name == "full" and g is None:
                    for col in ("successes", "rescued", "spoiled"):
                        assert rows[col] == int(historical[arm][col])
                    assert rows["different_choices"] == int(historical[arm]["switches"])
                groups.append(rows)
    save(out / "decomposition.csv", comparison)
    save(out / "goals.csv", groups)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    run(parser.parse_args().out)
