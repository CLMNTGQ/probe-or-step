"""Post hoc three-option policy on the historical bank. All scores are gross until selection."""
import argparse
from pathlib import Path

import numpy as np

from common import ARMS, FEES, FIT, LOADS, RADII, ROOT, bank, bootstrap, save
from decision import inputs
from packet import fit
from switch import INDEX, QUERIES, contrast, predict, switches

FIXED, DIRECT, ARC, MASK_D, MASK_P, SHUFFLE_P = range(6)
MODES = {"full": [FIXED, DIRECT, ARC], "mask_arc": [FIXED, DIRECT, MASK_P],
         "mask_both": [FIXED, MASK_D, MASK_P]}


def apply(xy, obs, hit, uninterrupted, train, test):
    """Fit on train only. Return per-state outcomes for each rule, never the queried labels."""
    u = uninterrupted.reshape(-1, 4, 8, QUERIES)
    command = u[train].sum((0, 1)).argmax(0)
    fixed = u[test].reshape(-1, 8, QUERIES)[:, command, INDEX]
    active, masked = [], []
    for j, arm in enumerate(ARMS):
        x, y, target = obs[..., j, :], hit[:, :, :, j], xy[..., j, :, :]
        primary, fallback, _ = fit(x[train], y[train])
        full = predict(x[train], target[train], x[test], arm)["full"]
        bit = switches(full, primary, fallback)
        actual = y[test].reshape(-1, 8, QUERIES).astype(float)
        base = actual[:, primary, INDEX]
        delta = actual[:, fallback, INDEX] - base
        masked.append(base)
        active.append(base + bit * delta)
        if arm == ARMS[1]:
            shuffled = base + bit.mean(0) * delta
    return np.stack((fixed, *active, *masked, shuffled))


def collect(raw):
    fit_ids = np.arange(FIT)
    held = np.arange(FIT, len(raw["id"]))
    forecast, observed = [], []
    for l, k in np.ndindex(3, 12):
        xy = raw["fork_xy"][:, l][:, :, [0, k]].astype(float) * 1000
        args = xy, *inputs(raw, l, k)
        cross = [apply(*args, fit_ids[fit_ids != f], [f])[:5].mean(1) for f in fit_ids]
        forecast.append(np.mean(cross, 0))
        observed.append(apply(*args, fit_ids, held))
    return np.stack(forecast, 1), np.stack(observed, 2)


def choose(pred, fee):
    """Only public probabilities at the fitting stage are admitted here."""
    if pred.shape[0] != 3 or not np.isfinite(pred).all() or np.any((pred < 0) | (pred > 1)):
        raise ValueError("Expected three finite probability estimates per query")
    free = (pred[DIRECT] > pred[FIXED]).astype(int)
    return np.where(pred[ARC] > np.maximum(pred[FIXED], pred[DIRECT]) + fee, ARC, free)


def take(data, index):
    return np.take_along_axis(data, index.reshape((1,) * (data.ndim - 2) + index.shape),
                              axis=0)[0]


def score(pred, observed, fee):
    """Predictions [option,setting,query]. Observations [option,state,setting,query]."""
    detail, policies, by_mode = [], [], {}
    for mode, fields in {**MODES, "goal_radius": MODES["full"]}.items():
        forecast, actual = pred[fields], observed[fields]
        if mode == "goal_radius":
            forecast = np.broadcast_to(forecast.mean(1, keepdims=True), forecast.shape)
        picked = choose(forecast, fee)
        free = (forecast[DIRECT] > forecast[FIXED]).astype(int)
        cost = fee * (picked == ARC)
        net = take(actual, picked) - cost
        by_mode[mode] = net
        gain = forecast[ARC] - take(forecast, free) - fee
        measured = actual[ARC].mean(0) - take(actual, free).mean(0) - fee
        best = actual.mean(1)
        best[ARC] -= fee
        policies.append(dict(fee_pts=100*fee, policy=mode, queries=picked.size,
                             fixed=(picked == FIXED).sum(), forward=(picked == DIRECT).sum(),
                             arc=(picked == ARC).sum(),
                             predicted_pts=100*(take(forecast, picked) - cost).mean(),
                             observed_pts=100*net.mean(),
                             advantage_mae_pts=100*np.abs(gain-measured).mean(),
                             regret_pts=100*(best.max(0)-net.mean(0)).mean()))
        if mode == "full":
            base = take(actual, free)
            no_packet = observed[MODES["mask_both"]]
            arc_mask = take(observed[MODES["mask_arc"]], picked) - cost
            both_mask = take(no_packet, picked) - cost
            shuffle = take(observed[[FIXED, DIRECT, SHUFFLE_P]], picked) - cost
            paying = picked == ARC
            motion = paying * (no_packet[ARC] - take(no_packet, free))
            sensor = paying * (actual[ARC] - no_packet[ARC])
            displaced = paying * (take(no_packet, free) - base)
            np.testing.assert_allclose(net-base, motion + sensor + displaced - cost, atol=1e-14)
            np.testing.assert_allclose(net-arc_mask, sensor, atol=1e-14)
            parts = dict(masked_motion=motion, arc_reading=sensor, displaced_free_reading=displaced,
                         payment=np.broadcast_to(-cost, base.shape))
            for s, q in np.ndindex(picked.shape):
                detail.append(dict(fee_pts=100*fee, load_g=LOADS[s//12], tile=s%12,
                                   goal=q//4, radius_mm=RADII[q%4], choice=picked[s,q],
                                   free=free[s,q], predicted_advantage_pts=100*gain[s,q],
                                   observed_advantage_pts=100*measured[s,q],
                                   net_pts=100*net[:,s,q].mean(),
                                   fixed_pts=100*actual[FIXED,:,s,q].mean(),
                                   free_pts=100*base[:,s,q].mean(),
                                   same_choice_arc_masked_pts=100*arc_mask[:,s,q].mean()))
    refs = dict(fixed=observed[FIXED], chosen_free=base, mask_arc_same_choice=arc_mask,
                mask_both_same_choice=both_mask, shuffle_arc_same_choice=shuffle,
                mask_arc_reselected=by_mode["mask_arc"], mask_both_reselected=by_mode["mask_both"],
                goal_radius=by_mode["goal_radius"])
    effects = {"vs_" + k: by_mode["full"] - v for k, v in refs.items()}
    return policies, detail, {**effects, **parts}


def run(out):
    out.mkdir(exist_ok=True, parents=True)
    pred, observed = collect(bank(ROOT / "bank"))
    rates, details, comparisons = [], [], []
    w = bootstrap()
    for fee in FEES:
        policies, detail, effects = score(pred, observed, fee)
        rates.extend(policies)
        details.extend(detail)
        for label, value in effects.items():
            est, lo, hi = contrast(100 * value, w)
            queries = value.mean(0)
            cells = queries.reshape(36, 5, 4).mean(1)
            comparisons.append(dict(fee_pts=100*fee, contrast=label, points=est, low=lo, high=hi,
                                    positive_720=(queries > 1e-12).sum(),
                                    negative_720=(queries < -1e-12).sum(),
                                    positive_144=(cells > 1e-12).sum(),
                                    negative_144=(cells < -1e-12).sum()))
    save(out / "menu.csv", rates)
    save(out / "menu_contrasts.csv", comparisons)
    save(out / "menu_queries.csv", details)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    run(parser.parse_args().out)
