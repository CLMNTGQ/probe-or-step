"""Hybrid planning using calibration scenarios and learned recurrent feedback."""
import json
import numpy as np
from experiment import COMMANDS, GOALS, PROBE, generate_bank, paired
from recurrent import fit, play
from transfer import mixed_bank


def forecast(net):
    rng = np.random.default_rng(550)
    n = 512
    samples = np.array([.8, .14]) + rng.random((n, 2)) * [.32, .09]
    calibration = generate_bank(samples)
    noise = rng.normal(size=(n, 8, 3))
    selections = []
    for route in GOALS:
        goals = np.tile(route, (n, 1))
        full, masked = [np.stack([play(net, calibration, goals, noise, a, hide)[0].mean(0)
                                  for a in range(len(COMMANDS))]) for hide in (False, True)]
        selections.append([int(x.argmax()) for x in
                           (full[:, -1], masked[:, -1], full[:PROBE, -1], full[:, 0])])
    return np.array(selections)


def evaluate():
    rng = np.random.default_rng(92405)
    n = 512
    x = rng.random((n, 2))
    wide = np.array([.72, .11]) + x * [.48, .15]
    worlds = dict(familiar=generate_bank(np.array([.8, .14]) + x * [.32, .09]),
                  dry=generate_bank(wide), mixed=mixed_bank(wide, rng.uniform(.3, 1.2, n)))
    goals = rng.integers(len(GOALS), size=n)
    noise = rng.normal(size=(n, 8, 3))
    scores = {family: [] for family in worlds}
    choices = []
    for seed in [11, 29, 47]:
        model = fit(seed, True, False)
        table = forecast(model)
        choices.append(table.tolist())
        for family, world in worlds.items():
            episode = np.empty((n, 4, 4))
            for g in range(len(GOALS)):
                subset = goals == g
                args = (model, world[subset], GOALS[goals[subset]], noise[subset])
                episode[subset] = np.stack([play(*args, a)[0] for a in table[g]], axis=1)
            scores[family].append(episode)
    result = {"choices": choices}
    for family, trials in scores.items():
        full, masked, direct, short = np.mean(trials, axis=0).transpose(1, 0, 2)
        result[family] = dict(utility=full.mean(0).tolist(), anticipation=paired(full-masked),
                              gain_over_direct=paired(full-direct), horizon_gain=paired(full-short))
    return result


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
