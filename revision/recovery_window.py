"""Analytical design checks only. Run with Python 3.12, standard library only.

Rows are equiprobable worlds, columns are continuations. Smaller error is better.
Infinity means an invariant violation. Channels give P(bit=1 | world) as Fractions.
"""
from fractions import Fraction as Q
from itertools import product
from math import inf, isnan

COST = Q(1, 20)
HALF = Q(1, 2)


def thresholds(errors):
    """First tolerance for any, world-specific and shared successful plans."""
    if len(errors) != 2 or not errors[0] or len(errors[0]) != len(errors[1]):
        raise ValueError("two nonempty rows of equal length required")
    if any(v < 0 or isnan(v) for row in errors for v in row):
        raise ValueError("errors must be nonnegative")
    best = [min(row) for row in errors]
    return min(best), max(best), min(map(max, zip(*errors)))


def purchase_window(direct, probes, cost=COST):
    """Return [L,U) for a refusal becoming a purchase. L >= U means empty.

    Each probe is (errors, (p0,p1)). Use exact rational costs and probabilities
    for boundary ties. The channel and plans must be fixed across tolerances.
    """
    if not 0 < cost < HALF:
        raise ValueError("requires 0 < cost < 1/2")
    first, _, upper = thresholds(direct)
    ready = inf
    for errors, (p0, p1) in probes:
        if not (0 <= p0 <= 1 and 0 <= p1 <= 1):
            raise ValueError("invalid channel")
        _, separate, shared = thresholds(errors)
        upper = min(upper, shared)
        if abs(p0-p1) > 2*cost:
            ready = min(ready, separate)
    return max(first, ready), upper


def enumerate_scores(errors, channel, radius):
    """Reference calculation by enumerating every bit-to-continuation policy."""
    n = len(errors[0])
    blind = max(Q(sum(row[i] <= radius for row in errors), 2) for i in range(n))
    def score(i, j):
        return sum((1-p)*(row[i] <= radius)+p*(row[j] <= radius)
                   for row, p in zip(errors, channel))*HALF
    return blind, max(score(i, j) for i, j in product(range(n), repeat=2))


def check():
    if not __debug__:
        raise RuntimeError("run without -O to enable checks")
    channels = [(Q(0), Q(0)), (Q(1, 4), Q(7, 20)), (Q(1, 4), Q(9, 25)),
                (Q(1), Q(0)), (Q(0), Q(1))]
    matrices = [(z[:2], z[2:]) for z in product((1, 2, inf), repeat=4)]
    # At a single radius, all possible two-world, two-plan binary success masks.
    masks = [(z[:2], z[2:]) for z in product((0, inf), repeat=4)]
    cases = 0
    for e in matrices:
        _, lo, hi = thresholds(e)
        for channel in channels:
            for r in (0, 1, 2, 3):
                b, f = enumerate_scores(e, channel, r)
                expected = HALF*abs(channel[0]-channel[1]) if lo <= r < hi else Q(0)
                assert f-b == expected
                cases += 1
    refs = {(e, ch): enumerate_scores(e, ch, 0) for e in masks for ch in channels}
    triples = 0
    for d, a, b in product(masks, repeat=3):
        value = refs[d, channels[0]][0]
        for x, y in product(channels, repeat=2):
            lo, hi = purchase_window(d, [(a, x), (b, y)])
            blind_a, full_a = refs[a, x]
            blind_b, full_b = refs[b, y]
            decision = max(blind_a, blind_b) <= value+COST < max(full_a, full_b)
            assert (lo <= 0 < hi) == decision
            triples += 1
    # Positive, negative, exact price tie and an uninformative blind competitor.
    direct = ((1,), (6,))
    probe = ((1, 5), (5, 2))
    assert purchase_window(direct, [(probe, channels[-1])]) == (2, 5)
    assert purchase_window(direct, [(probe, channels[1])])[0] == inf
    assert purchase_window(direct, [(probe, channels[-1]), (((3,), (3,)), channels[0])]) == (2, 3)
    assert purchase_window(direct, [(((1,), (inf,)), channels[-1])])[0] == inf
    # Information available to the planner matters. Two indistinguishable contexts,
    # each allowing a perfect direct plan, require opposite plans when pooled.
    for i, row in enumerate(((0, inf), (inf, 0))):
        known = (Q(i), Q(i))
        assert purchase_window((row, row), [((row, row), known)])[1] == 0
    pooled = ((0, inf), (inf, 0))
    assert purchase_window(pooled, [(pooled, channels[-1])]) == (0, inf)
    print(f"PASS: {cases} fixed-motion checks, {triples} signed choices and boundary examples.")
    print("Constructed finite cases only. No robot, learning or population inference.")


if __name__ == '__main__':
    check()
