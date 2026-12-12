"""Fresh continuous-parameter and withheld drag-family evaluation."""
import argparse
import json
from pathlib import Path

import numpy as np

from experiment import COMMANDS, GOALS, PROBE, generate_bank, learn, paired, plans, rollout


def physical_latents(model):
    # High pulse exceeds breakaway friction for every calibration object.
    mu = -model[:, PROBE, 2] / 9.81
    inv_mass = (model[:, PROBE, 1] + mu * 9.81) / COMMANDS[PROBE, 0]
    coordinates = np.stack([inv_mass, mu], axis=1)
    spread = np.ptp(coordinates, axis=0)
    axes = np.linspace(coordinates.min(0) - .25 * spread,
                       coordinates.max(0) + .25 * spread, 5)
    inv_grid, mu_grid = np.meshgrid(*axes.T)
    return (np.column_stack([1 / inv_mass, mu]),
            np.column_stack([1 / inv_grid.ravel(), mu_grid.ravel()]))


def mixed_bank(context, damping):
    mass, mu = context.T
    rate = damping / mass
    bank = []
    for force, width in COMMANDS:
        direction = np.sign(force)
        drive = np.maximum(0, abs(force)/mass - 9.81 * mu)
        kernel = -np.expm1(-rate * width) / rate
        velocity = drive * kernel
        driven = drive * (width - kernel) / rate
        coast_time = np.log1p(rate * velocity / (mu * 9.81)) / rate
        if np.any(coast_time + width > 2):
            raise ValueError("Mixed-contact trajectory exceeds a slot")
        coast = (velocity - mu * 9.81 * coast_time) / rate
        braking = -direction * (velocity > 0) * (mu * 9.81 + rate * velocity)
        bank.append(np.stack([direction * (driven + coast), direction * drive, braking,
                              abs(force) * driven], axis=-1))
    return np.stack(bank, axis=1)


def evaluate(n):
    rng = np.random.default_rng(92402)
    modes = np.column_stack([rng.uniform(.72, 1.20, n), rng.uniform(.11, .26, n)])
    damping = rng.uniform(.3, 1.2, n)
    index = np.arange(n)
    goal_ids = rng.integers(len(GOALS), size=n)
    noise = rng.normal(size=(n, 8, 3))
    original, _ = learn()
    four, grid = physical_latents(original)
    models = {"prototypes": original, "physical_four": generate_bank(four),
              "physical_grid": generate_bank(grid)}
    outputs = {"dry": {}, "mixed": {}}
    returns = {}
    for name, model in models.items():
        prior = np.full(len(model), 1 / len(model))
        first = np.array([plans(model, goal, prior, False, g * 4)[0]
                          for g, goal in enumerate(GOALS)])[goal_ids]
        for family, world in (("dry", generate_bank(modes)), ("mixed", mixed_bank(modes, damping))):
            args = (model, world, index, index, np.tile(prior, (n, 1)), GOALS[goal_ids], noise)
            utility, hits = rollout(*args, first[:, 0])
            direct = rollout(*args, first[:, 2])[0]
            masked_choice = rollout(*args, first[:, 1])[0]
            if name == "prototypes":
                returns[family] = utility
            outputs[family][name] = dict(docks=hits.mean(0).tolist(),
                                         utility=utility.mean(0).tolist(),
                                         gain_over_prototypes=paired(utility-returns[family]),
                                         probe_rate=float((first[:,0] == PROBE).mean()),
                                         gain_over_direct=paired(utility-direct),
                                         anticipation=paired(utility-masked_choice))
    return outputs


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--episodes", type=int, default=512)
    cli.add_argument("--output", type=Path, required=True)
    opt = cli.parse_args()
    opt.output.write_text(json.dumps(evaluate(opt.episodes), indent=2) + "\n")
