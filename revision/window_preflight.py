"""Algebraic checks for the proposed gain perturbation. No rollouts or outcomes."""
from itertools import product, combinations
from math import expm1, log1p
from window_data import CMD


def preflight():
    # dense.py and recovery_generate.py. Convex combinations do not enlarge bounds.
    actions = list(product((.21, .23, .25, .27), (.55, .65, .75, .85)))
    ordinary = [actions[i] for i in [1, 4, 6, 9]]
    fine = set(ordinary)
    for a, b in combinations(ordinary, 2):
        fine.add(tuple(round((u+v)/2, 8) for u, v in zip(a, b)))
    gain = 1+10/25
    requests = fine | {(0., 1.), (0., -1.)}
    x = max(abs(v) for v, _ in requests)
    w = max(abs(yaw) * gain for _, yaw in requests)
    # Pinned inference interface, default walking mode.
    assert x <= .3 and w <= 1.5
    print(f'Walk: {len(ordinary)} -> {len(fine)} commands, max {x:.2f} m/s, {w:.2f} rad/s')
    walk_counts = len(ordinary), len(fine)

    gain = 1+.045/.13
    ordinary = sorted(map(tuple, CMD[:7].tolist()))
    fine = set(ordinary)
    for a, b in zip(ordinary, ordinary[1:]):
        fine.add(tuple((u+v)/2 for u, v in zip(a, b)))
    # Bound over the entire admitted domain at minimum friction and mass
    # and maximum gain. Includes both probe directions by symmetry.
    b, k = 9.81*.095, .8
    def duration(force, t):
        a = max(0., abs(force)*gain/.64-b)
        speed = a*(-expm1(-k*t))/k
        return t+log1p(k*speed/b)/k

    requests = fine | {tuple(CMD[7].tolist())}
    longest = max(duration(f, t) for f, t in requests)
    assert longest <= 2.
    print(f'Push: {len(ordinary)} -> {len(fine)} commands, max slot use {longest:.9f} s')
    for name, n, k1, k2 in [('Walk', 64, *walk_counts), ('Push', 768, len(ordinary), len(fine))]:
        number = (lambda k: k*k) if name=='Walk' else (lambda k: k*(k+1)//2)
        print(f'{name}: {n*2*3*number(k1)} base, {n*2*3*number(k2)} dense branches including base')


if __name__ == '__main__':
    preflight()
