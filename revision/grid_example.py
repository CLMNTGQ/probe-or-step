"""Exact arithmetic for the illustrative two-state problem in PHASE2.md."""
from fractions import Fraction as F

prior = F(49, 100)
safe = F(4, 5)
cost = F(1, 20)
# Signal + has joint masses 51/200 for state 1 and 49/200 for state 0.
p_plus_1 = F(51, 98)
p_plus_0 = F(49, 102)
p_plus = prior * p_plus_1 + (1 - prior) * p_plus_0
post = [prior * (1 - p_plus_1) / (1 - p_plus), prior * p_plus_1 / p_plus]
assert p_plus == F(1, 2) and post == [F(47, 100), F(51, 100)]
assert sum(post) / 2 == prior

def value(b):
    return max(safe, b)

def nearest(b):
    return value(int(b > F(1, 2)))

def linear(b):
    return (1 - b) * value(0) + b * value(1)

def fine(b):
    return value(F(round(100 * b), 100))

for solver, expected in [(value, -cost), (nearest, cost), (linear, -cost), (fine, -cost)]:
    direct = solver(prior)
    full = sum(map(solver, post)) / 2 - cost
    blind = solver(prior) - cost
    assert full - direct == expected and blind - direct == -cost
    print(solver.__name__, 'full minus direct', full - direct, 'blind minus direct', blind - direct)
