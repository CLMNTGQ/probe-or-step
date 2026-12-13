"""Independent integration, measurement masking and replay checks."""
import sys
import numpy as np
from scipy.integrate import solve_ivp
from adapt_laws import grid, world, LAWS, METHODS, p, rng, SPAN, CENTER, packets
from adapt_plan import evaluate, PAIR, BUDGETS
from hybrid_plan import contexts


def integrate(pair, cmd, tag):
    m, mu = pair
    force, width = cmd
    direction = np.sign(force)
    f = abs(force)*(.65 if tag == 'directional' and force < 0 else 1.)
    if f/m <= 9.81*mu:
        return np.zeros(3)
    def motion(u):
        def derivative(t, state):
            v = state[1]
            drag = 2.4*v*v if tag == 'quadratic' else (2.4 if tag == 'linear' else .8)*v
            return v, u/m-9.81*mu-drag
        return derivative

    def stop(t, state):
        return state[1]
    stop.terminal = True
    args = dict(rtol=1e-11, atol=1e-13)
    end = solve_ivp(motion(f), [0, width], [0, 0], **args).y[:, -1]
    free = solve_ivp(motion(0), [0, 2-width], end, events=stop, **args)
    assert free.status == 1
    return direction*np.array([free.y[0, -1], end[1]/width, -end[1]/free.t[-1]])


def checks(data):
    pairs, noise = data['settings'], data['noise']
    assert np.array_equal(pairs, CENTER + rng(220).uniform(-1, 1, (48, 2))*SPAN)
    assert np.array_equal(noise, rng(221).normal(size=(48, 8, 3, 3))*p.SIGMA)
    ode = branches = 0
    for tag in LAWS:
        truth = world(pairs, tag)
        for i in range(0, 48, 4):
            for j, cmd in enumerate(p.COMMANDS):
                ref = integrate(pairs[i], cmd, tag)
                assert np.allclose(truth[i, j], ref, rtol=1e-8, atol=1e-9)
                ode += 1
        for n, b, nr, nc in BUDGETS:
            first = data[tag+'_first'][:, :nr, :nc]
            idx = np.arange(nr)[None, :, None]
            start = truth[idx, 1, 0]+truth[idx, first, 0]
            for key in METHODS:
                prefix = f'{tag}_{n}_{key}_'
                plans = PAIR[data[prefix+'suffix']]
                for j in range(3):
                    a, c = plans[..., j, 0], plans[..., j, 1]
                    x = start + (truth[idx, 7, 0] if j else 0)
                    x = x + truth[idx, a, 0]+truth[idx, c, 0]
                    assert np.array_equal(abs(x-.13) <= p.RADIUS, data[prefix+'hit'][..., j])
                    branches += x.size
                assert np.isfinite(data[prefix+'forecast']).all()
                if tag == 'directional':
                    mask = first <= 3
                    for field in ('suffix', 'forecast'):
                        twin = prefix.replace('directional', 'stable')
                        assert np.allclose(data[prefix+field][mask], data[twin+field][mask], atol=1e-12, rtol=0)
    assert np.array_equal(data['directional_first'], data['stable_first'])
    cols = [0, 1, 2, 3, 7]
    assert np.array_equal(world(pairs, 'directional')[:, cols], world(pairs, 'stable')[:, cols])
    print(ode, 'ODE comparisons and', branches, 'terminal branch checks passed')
    h, beta, variable = grid()
    bank = packets(h, beta)[:512]
    for tag in LAWS:
        truth = world(pairs[:4], tag)
        ctx = contexts(truth, noise[:4], lambda x: data[tag+'_first'][0, :4])
        s, f, m, d = evaluate(bank, variable[:512], ctx, 64)
        alt = evaluate(bank, variable[:512], (*ctx[:3], -ctx[3]), 64)
        assert np.array_equal(s[..., :2], alt[0][..., :2])
        assert all(np.array_equal(a, b) for a, b in [(f, alt[1]), (m, alt[2]), (d[..., 0, :], alt[3][..., 0, :])])
        name = tag+'_512_bayes_'
        assert np.array_equal(s, data[name+'suffix'][0, :4])
        assert np.allclose(f, data[name+'forecast'][0, :4])
    print('shared positive prefix, latent-model replay and future-packet isolation passed')


if __name__ == '__main__':
    with np.load(sys.argv[1]) as raw:
        checks(dict(raw))
