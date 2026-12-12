"""Numerical and paired intervention checks for the analytical benchmark."""
import numpy as np
from scipy.integrate import solve_ivp
from experiment import COMMANDS, MODES, generate_bank, learn, rollout, GOALS, PROBE
from transfer import mixed_bank


def main():
    np.testing.assert_allclose(mixed_bank(MODES, np.full(4, 1e-5)), generate_bank(MODES),
                               atol=2e-5)
    mixed = mixed_bank(MODES, np.full(4, .75))
    for k, (mass, mu) in enumerate(MODES):
        for j, (force, width) in enumerate(COMMANDS):
            if abs(force) / mass <= 9.81 * mu:
                assert mixed[k, j, 0] == 0
                continue
            def integrate(force_magnitude, initial, end, stop=None):
                def rhs(t, state):
                    return [state[1], (force_magnitude - .75 * state[1]) / mass - 9.81 * mu]
                return solve_ivp(rhs, (0, end), initial, events=stop, rtol=1e-10, atol=1e-12)
            driven = integrate(abs(force), [0., 0.], width)
            def rest(t, state):
                return state[1]
            rest.terminal = True
            coast = integrate(0., driven.y[:, -1], 2-width, rest)
            assert coast.status == 1
            np.testing.assert_allclose(coast.y[0, -1], abs(mixed[k, j, 0]), atol=1e-8)
    model, _ = learn()
    idx = np.arange(4)
    args = (model, generate_bank(MODES), idx, idx, np.full((4, 4), .25),
            np.tile(GOALS[0], (4, 1)), np.zeros((4, 8, 3)), PROBE)
    np.testing.assert_allclose(rollout(*args, mask=True)[0], rollout(*args, forget=0)[0])


if __name__ == "__main__":
    main()
