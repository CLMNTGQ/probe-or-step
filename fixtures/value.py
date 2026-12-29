"""Enumerate the two-bit decision with known candidate mechanics and priors."""
import argparse
import csv
from itertools import product
from math import erfc, sqrt
from pathlib import Path

import numpy as np

from dynamics import simulate

PAIRS = {"stiffness": ((100., .16), (340., .16)),
         "relaxation": ((200., .04), (200., .28))}
LAUNCH = np.array([0., .24, .42, .60])
CORR = np.arange(-12, 13) / 20
GOALS = (-10, 10)
PRIORS = (.1, .5, .9)
PRICES = (0, 1, 5, 10)
CASES = list(product(PAIRS, range(4), (.55, 1., 1.45)))
TOL = 1e-12


def branches(dt, reverse=False):
    """Integrate all prefixes, then give every continuation a copy of the full state."""
    m = np.array([c[2] for c in CASES])[:, None, None, None]
    level = np.array([c[1] for c in CASES])[:, None, None, None]
    worlds = np.array([PAIRS[c[0]] for c in CASES])
    if reverse:
        worlds = worlds[:, ::-1]
    k, tau = (worlds[:, :, j, None, None] for j in (0, 1))

    def rhs(state):
        x, v, r, y, w = state
        f = (level == 3) * (95 * (x - y) + v - w)
        elastic = (level >= 2) * 260 * np.maximum(x - .01, 0)
        relax = (level >= 1) * 80 * (x - r)
        a = (-k * x - 3 * v - relax - elastic - f) / m
        return np.stack((v, a, (x - r) / tau, w, (f - 140 * y - 1.2 * w) / .45))

    def advance(z, ms):
        n = round(.001 * ms / dt)
        assert abs(n * dt - ms * .001) < 1e-13
        for _ in range(n):
            a = rhs(z)
            b = rhs(z + dt * .5 * a)
            c = rhs(z + dt * .5 * b)
            d = rhs(z + dt * c)
            z = z + (dt / 6) * (a + 2 * b + 2 * c + d)
        return z

    initial = np.zeros((5, len(CASES), 2, len(LAUNCH), 1))
    initial[1, ...] = LAUNCH[:, None]
    early = advance(initial, 40)
    late = advance(early, 60)
    fork = np.repeat(late, len(CORR), axis=-1)
    fork[1] += CORR
    final = advance(fork, 100)
    x = 1000 * np.concatenate((early[0], late[0], final[0]), axis=-1)
    if not np.isfinite(x).all():
        raise ValueError("Nonfinite trajectory")
    if reverse:
        return x[:, ::-1]
    original = simulate(m[..., 0], k[..., 0], tau[..., 0], LAUNCH, level[..., 0], dt)
    uncorrected = x[..., [0, 1, 2 + np.flatnonzero(CORR == 0).item()]]
    error = np.max(abs(uncorrected - original[..., [1, 4, 9]]))
    assert error < 1e-10
    return x, error


def channel(x):
    """Row w gives the bit probabilities given candidate w. Resolve both Gaussian tails."""
    z = (x - np.mean(x)) / (sqrt(2.) * 1.5)
    return np.array([[.5 * erfc(v), .5 * erfc(-v)] for v in z])


def choose(values):
    return int(np.flatnonzero(values >= np.max(values) - TOL)[0])


def best_policy(joint, success):
    # joint[w, j] is the probability of the hidden world and the observed packet.
    scores = joint.T @ success
    indices = [choose(s) for s in scores]
    return scores[np.arange(len(indices)), indices].sum(), indices


def evaluate(success, prior, free, paid):
    """An outcome table is public under this idealized prior. The realized world is hidden."""
    pair = prior[:, None, None] * free[:, :, None] * paid[:, None, :]
    early = pair.sum(axis=2)
    full, actions = best_policy(pair.reshape(2, 4), success)
    partial, free_actions = best_policy(early, success)
    blind, _ = best_policy(prior[:, None], success)
    # P(world, free) P(paid | free). Keep the original decoder for all four bit pairs.
    p_early = early.sum(axis=0)
    conditional = np.divide(pair.sum(axis=0), p_early[:, None],
                            out=np.zeros((2, 2)), where=p_early[:, None] > 0)
    broken = early[:, :, None] * conditional[None, :, :]
    exchange = (broken.reshape(2, 4) * success[:, actions]).sum()
    perfect = prior @ success.any(axis=1)
    uninterrupted = prior @ success[:, len(CORR) // 2]
    assert exchange <= partial + 5*TOL
    assert uninterrupted <= blind + TOL and blind <= partial + 2*TOL
    assert partial <= full + 4*TOL and full <= perfect + 4*TOL
    return dict(two=full, free=partial, exchanged=exchange, blind=blind,
                uninterrupted=uninterrupted, perfect=perfect,
                two_rule=" ".join(map(str, actions)), free_rule=" ".join(map(str, free_actions)))


def scores(x):
    fixed, choices = [], []
    for i, (contrast, level, mass) in enumerate(CASES):
        for goal, p in product(GOALS, PRIORS):
            key = dict(contrast=contrast, level=level, kg=mass, goal_mm=goal, p=p)
            options = []
            for j, speed in enumerate(LAUNCH):
                u, v = x[i, :, j, 0], x[i, :, j, 1]
                success = abs(x[i, :, j, 2:] - goal) <= 2.5
                values = evaluate(success, np.array([1-p, p]), channel(u), channel(v))
                options.append(values)
                disjoint = success.any(axis=1).all() and not success.all(axis=0).any()
                fixed.append(dict(**key, launch=speed, disjoint=int(disjoint), **values))
            def arg(field):
                return choose(np.array([o[field] for o in options]))
            def top(field):
                return options[arg(field)][field]
            pick = arg("two")
            selected = options[pick]
            advantage = top("two") - top("free")
            exchange_gain = top("two") - selected["exchanged"]
            if contrast == "relaxation" and level == 0:
                assert abs(advantage) <= TOL
            choices.append(dict(**key, two_launch=LAUNCH[pick], free_launch=LAUNCH[arg("free")],
                                two=top("two"), free=top("free"), matched_free=selected["free"],
                                exchange=selected["exchanged"], blind=top("blind"),
                                uninterrupted=top("uninterrupted"), perfect=top("perfect"),
                                wait_free=options[0]["free"], wait_two=options[0]["two"],
                                gain_pts=100*advantage, exchange_gain_pts=100*exchange_gain))
    return fixed, choices


def price_rows(choices):
    for case in choices:
        for cost in PRICES:
            net = case["gain_pts"] - cost
            matched = case["exchange_gain_pts"] - cost
            yield dict(**case, fee_pts=cost, net_pts=net, matched_net_pts=matched,
                       buy=int(net > 100*TOL), beats_both=int(min(net, matched) > 100*TOL))


def write(path, rows):
    def fmt(x):
        return f"{x:.12g}" if isinstance(x, (float, np.floating)) else x
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows({k: fmt(v) for k, v in r.items()} for r in rows)


def run(out):
    x, err2 = branches(.002)
    y, err1 = branches(.001)
    for h, data in [(.002, x), (.001, y)]:
        np.testing.assert_array_equal(data, branches(h, True))
    fixed, choices = scores(x)
    _, fine = scores(y)
    prices = list(price_rows(choices))
    refined = list(price_rows(fine))
    flips = lambda g: np.count_nonzero((abs(x[..., 2:] - g) <= 2.5) != (abs(y[..., 2:] - g) <= 2.5))
    checks = dict(branches=x[..., 2:].size, reference_error_2ms=err2, reference_error_1ms=err1,
                  max40_mm=abs(x[..., 0] - y[..., 0]).max(),
                  max100_mm=abs(x[..., 1] - y[..., 1]).max(),
                  max200_mm=abs(x[..., 2:] - y[..., 2:]).max(),
                  success_flips=sum(map(flips, GOALS)),
                  buy_flips_5=sum(a["buy"] != b["buy"] for a, b in zip(prices, refined, strict=True)
                                  if a["fee_pts"] == 5),
                  max_gain_shift_pts=max(abs(a["gain_pts"] - b["gain_pts"])
                                         for a, b in zip(choices, fine, strict=True)))
    summary = []
    for p, fee, pair, level in product(PRIORS, PRICES, PAIRS, range(4)):
        rows = [r for r in prices if (r["p"], r["fee_pts"], r["contrast"], r["level"])
                == (p, fee, pair, level)]
        assert len(rows) == 6
        summary.append(dict(p=p, fee_pts=fee, contrast=pair, level=level,
                            buys=sum(r["buy"] for r in rows), passes=sum(r["beats_both"] for r in rows),
                            min_net_pts=min(r["net_pts"] for r in rows),
                            max_net_pts=max(r["net_pts"] for r in rows)))
    paths = []
    for i, (pair, level, m) in enumerate(CASES):
        for j, v in enumerate(LAUNCH):
            for w in range(2):
                paths.append(dict(contrast=pair, level=level, kg=m, launch=v, world=w,
                                  x40=x[i,w,j,0], x100=x[i,w,j,1],
                                  **{f"x200_{q}": z for q, z in enumerate(x[i,w,j,2:])}))
    out.mkdir(parents=True, exist_ok=True)
    for table, rows in (("motions", paths), ("launches", fixed), ("prices", prices),
                        ("summary", summary), ("checks", [checks])):
        write(out / f"{table}.csv", rows)
    print(checks)
    if checks["success_flips"] or checks["buy_flips_5"]:
        raise RuntimeError("Decision instability, report as unresolved")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    run(parser.parse_args().out)
