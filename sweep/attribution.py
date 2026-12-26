"""Who benefits from correctly matching a packet? Evaluator only, historical 60 + 20."""
import argparse
from pathlib import Path
import numpy as np
from common import ARMS, FIT, ROOT, bank, bootstrap, save
from decision import inputs
from packet import fit
from switch import INDEX, METHODS, predict, switches


def choices(raw):
    # All measured prefix signals are applied to a fixed predictor before any swaps.
    for j, arm in enumerate(ARMS):
        bits = {m: [] for m in (*METHODS, "centroid")}
        gains = []
        for l, k in np.ndindex(3, 12):
            obs, y, _ = inputs(raw, l, k)
            x, reward = obs[..., j, :], y[:, :, :, j]
            training_xy = raw["fork_xy"][:FIT, l][:, :, [0, k], j].astype(float) * 1000
            a, b, _ = fit(x[:FIT], reward[:FIT])
            models = predict(x[:FIT], training_xy, x[FIT:], arm)
            shift = (models["full"] - models["mean"]).mean(axis=1, keepdims=True)
            models["centroid"] = models["mean"] + shift
            for name in bits:
                action = switches(models[name], a, b).reshape(32, 2, 2, 20)
                if k == 0:
                    np.testing.assert_array_equal(action[:, :, 0], action[:, :, 1])
                bits[name].append(action.astype(float))
            z = reward[FIT:].reshape(32, 2, 2, 8, 20).astype(float)
            gains.append(z[..., b, INDEX] - z[..., a, INDEX])
        yield arm, {m: np.concatenate(v, axis=3) for m, v in bits.items()}, np.concatenate(gains, axis=3)


def coefficients(x):
    """Four orthogonal contrasts of a uniformly weighted 2 by 2 table."""
    a, b, c, d = (x[:, i, j] for i, j in np.ndindex(2, 2))
    return [(a+b+c+d)/4, (a+b-c-d)/4, (a-b+c-d)/4, (a-b-c+d)/4]


def evaluate(bit, gain, weights):
    if bit.shape != gain.shape or bit.shape[1:3] != (2, 2):
        raise ValueError("Expected matched [family, launch, floor, query] tables")
    b, g = coefficients(bit), coefficients(gain)
    # Retain the query axis when recomputing the two marginal means in a resample.
    q = bit.shape[3]
    cross = (b[0] @ g[0].T) / q
    values = dict(independent=np.sum((weights @ cross) * weights, axis=1))
    values["family"] = weights @ np.diag(cross) - values["independent"]
    for i, key in enumerate(("launch", "floor", "interaction"), 1):
        values[key] = weights @ (b[i]*g[i]).mean(1)
    values["total"] = weights @ (bit * gain).mean((1, 2, 3))
    np.testing.assert_allclose(sum(values[k] for k in ("independent", "family", "launch", "floor",
                                                       "interaction")), values["total"], atol=1e-14)
    # Equal weight on the two assignments, including the identity.
    for axis, key in [(1, "launch"), (2, "floor")]:
        result = weights @ (((bit - np.flip(bit, axis)) * gain).mean((1, 2, 3)) / 2)
        np.testing.assert_allclose(result, values[key] + values["interaction"], atol=1e-14)
        values[key + "_matching"] = result
    # Enumerate both launch assignments and both floor assignments at fixed family.
    mixed = sum(np.roll(bit, (i, j), axis=(1, 2)) for i, j in np.ndindex(2, 2)) / 4
    within = weights @ ((bit - mixed) * gain).mean((1, 2, 3))
    np.testing.assert_allclose(within, values["total"] - values["independent"] -
                               values["family"], atol=1e-14)
    values["joint_matching"] = within
    # Uniformly permuting across all states gives a constant within each query.
    global_bit = bit.mean((0, 1, 2))
    np.testing.assert_allclose((global_bit * gain).mean(), cross.mean(), atol=1e-14)
    return {k: np.where(np.abs(v) < 1e-15, 0., v*100) for k, v in values.items()}


def rows(raw):
    weights = np.vstack((np.full(32, 1/32), bootstrap()))
    for arm, bits, gains in choices(raw):
        vals = {name: evaluate(bit, gains, weights) for name, bit in bits.items()}
        for control in ("translation", "centroid"):
            vals["full_minus_" + control] = {
                k: v - vals[control][k] for k, v in vals["full"].items()
            }
        for name, scores in vals.items():
            for component, v in scores.items():
                lo, hi = np.quantile(v[1:], [.025, .975])
                yield dict(prefix=arm, method=name, component=component, points=v[0],
                           low=lo, high=hi, equivalent_successes=v[0]*gains.size/100)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    save(parser.parse_args().out, rows(bank(ROOT / "bank")))
