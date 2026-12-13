"""Recompute the finite decision bounds and audit paired branches without refitting."""
import sys
from itertools import product
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from fork_data import banks, WORLDS, p
from fork_score import oracle, decide, policies, PRICE, EPS


def integrate(pair, cmd, reverse, quadratic):
    """Check signs, distance and accelerations via a numerical ODE with arrest."""
    m, mu = pair
    force, width = cmd
    applied = abs(force)*(reverse if force < 0 else 1.)
    if applied <= m*9.81*mu:
        return np.zeros(3)

    def motion(f):
        def derivative(t, state):
            v = state[1]
            drag = (.8 if quadratic is None else quadratic*v)*v
            return v, f/m-9.81*mu-drag
        return derivative

    def stop(t, state):
        return state[1]

    stop.terminal = True
    args = dict(rtol=1e-11, atol=1e-13)
    end = solve_ivp(motion(applied), [0, width], [0, 0], **args).y[:, -1]
    free = solve_ivp(motion(0), [0, 2-width], end, events=stop, **args)
    assert free.status == 1
    return np.sign(force)*np.array([free.y[0, -1], end[1]/width, -end[1]/free.t[-1]])


def ode_check(bank, fit):
    factor, drag = (.65, 2.4) if fit else (.50, 3.2)
    commands = np.vstack([p.COMMANDS, [-7.5, .075]])
    n = 0
    for i in np.linspace(0, len(bank['pairs'])-1, 16, dtype=int):
        for s, law in enumerate([(1., None), (factor, None), (1., drag)]):
            table = np.stack([integrate(bank['pairs'][i], cmd, *law) for cmd in commands])
            n += len(commands)
            np.testing.assert_allclose(table[7:], bank['z'][i, s], atol=1e-9, rtol=1e-8)
            if s == 0:
                origin = table[1, 0]+table[bank['first'][i], 0]
            moves = [0., table[7, 0], table[8, 0]]
            for a, distance in enumerate(moves):
                end = origin+distance+np.add.outer(table[:7, 0], table[:7, 0])
                # Enumerate ordered pairs independently, including swapped actions.
                ix = np.triu_indices(7)
                success = abs(end-.13) <= .045
                assert np.array_equal(success, success.T)
                np.testing.assert_array_equal(success[ix], bank['hits'][i, s, a])
    return n


def controls():
    # A direct plan in one world. The probe makes both solvable, with disjoint plans.
    trials = []
    for p0, p1 in [(0., 0.), (0., .1), (0., .11), (0., 1.), (1., 0.)]:
        q = np.zeros((2, 2, 2))
        q[0, 0, 0] = .5
        q[1] = .5*np.array([[1-p0, 1-p1], [p0, p1]])
        trials.append(q)
    r = decide(np.array(trials))
    assert r['switch'].tolist() == [False, False, True, True, True]
    # The same bit cannot justify a purchase if both worlds share a direct success.
    trials[-1][0, 0, 0] = 1.
    assert not decide(trials[-1])['switch']
    # A third action that already buys the same success blind suppresses a switch.
    q = np.stack([*trials[-2], trials[-1][0]])
    assert not decide(q)['switch'] and decide(q)['redirect']


def enumerate_plans(d, k):
    """Check against explicit pairs of continuations, including the blind diagonal."""
    truth, rule, stats = oracle(d, k)
    y = d['hits'][:, WORLDS, :k].astype(float)
    obs = d['bit'][..., :k, :]
    # For every suffix i chosen after bit 0 and j after bit 1, average over the worlds.
    val = (y[..., :, None]*obs[..., 0, None, None]+y[..., None, :]*obs[..., 1, None, None]).mean(2)
    blind = val.diagonal(axis1=-2, axis2=-1).max(-1)
    full = val.max((-2, -1))
    perfect = y.max(-1).mean(2)
    for x, key in [(blind, 'low'), (full, 'high')]:
        np.testing.assert_allclose(x[..., 1:].max(-1)-x[..., 0], rule[key], atol=1e-14)
    direct = blind[..., 0]
    no = blind[..., 1:].max(-1) <= direct+PRICE+EPS
    np.testing.assert_array_equal(no & (full[..., 1:].max(-1) > direct+PRICE+EPS), rule['switch'])
    assert (no & (perfect[..., 1:].max(-1) > direct+PRICE+EPS)).sum() == stats['pooled']['n_perfect']
    # Exchange the observed outcomes while leaving all forecast inputs untouched.
    pol = policies(d, k, truth)
    alt = policies(d, k, truth[..., ::-1, :])
    for name in pol:
        for key in ('denied', 'allowed', 'blind', 'seen'):
            np.testing.assert_array_equal(pol[name][key], alt[name][key])
        np.testing.assert_allclose(pol[name]['mask'], alt[name]['mask'], atol=1e-14)
        # Reconstruct the realized outcome one world and bit at a time.
        a = pol[name]['allowed']
        row, family = np.indices(a.shape[1:])
        total = np.zeros(a.shape)
        for w, b in product(range(2), repeat=2):
            suffix = np.take_along_axis(pol[name]['seen'][..., b], a[..., None], -1)[..., 0]
            total += .5*obs[row, family, w, a, b]*y[row, family, w, a, suffix]
        np.testing.assert_allclose(total-(a > 0)*PRICE, pol[name]['utility'], atol=1e-14)
    return int(np.prod(d['first'].shape)*2)


if __name__ == '__main__':
    root = Path(sys.argv[1])
    controls()
    for task in ('walk', 'push'):
        with np.load(root/f'fork_{task}_values.npz') as raw:
            data = dict(raw)
        fit, val, dec = banks(task, root)
        assert np.array_equal(data['seeds'], [1902813506, 807621550, 430535021, 623101704, 935119804])
        assert all(np.isfinite(v).all() for v in data.values())
        for key in ('hits', 'bit', 'first'):
            np.testing.assert_array_equal(data[key], val[key])
        np.testing.assert_array_equal(data['weights'], dec[0])
        np.testing.assert_array_equal(data['midpoint'], dec[1])
        np.testing.assert_allclose(data['bit'].sum(-1), 1., atol=1e-14)
        if task == 'walk':
            assert np.array_equal(data['frequency'], data['local'])
        else:
            for a, b in [('pairs', 'pairs'), ('history', 'x'), ('signal', 'z')]:
                np.testing.assert_array_equal(data[a], val[b])
            for bank in (fit, val):
                assert np.array_equal(bank['z'][:, 0, 0], bank['z'][:, 1, 0])
                assert (bank['bit'][:, 0, :, 1, 1] == 0).all()
            print(ode_check(fit, True)+ode_check(val, False), 'pulse ODE comparisons')
        for k in (2, 3):
            print(task, k, 'options,', enumerate_plans(data, k), 'paired contexts verified')
