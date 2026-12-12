"""Control context count, physical decoding, and initial planning horizon."""
import json
import numpy as np
from experiment import GOALS, generate_bank, learn, paired, plan_scores, rollout
from transfer import physical_latents, mixed_bank


def design(modes):
    inverse = 1 / modes[:, 0]
    friction = modes[:, 1]
    return np.column_stack((np.ones(len(modes)), inverse, friction, inverse * friction))


def banks():
    prototypes, _ = learn()
    four, grid = physical_latents(prototypes)
    weights = np.linalg.solve(design(four), prototypes.reshape(4, -1))
    interpolated = (design(grid) @ weights).reshape(len(grid), *prototypes.shape[1:])
    interpolated[..., 3] = interpolated[..., 3].clip(min=0)
    axes = np.linspace(design(four)[:, 1:3].min(0), design(four)[:, 1:3].max(0), 5)
    inv, mu = np.meshgrid(*axes.T)
    interior = np.column_stack((1 / inv.ravel(), mu.ravel()))
    return dict(physical=generate_bank(grid), bilinear=interpolated,
                interior=generate_bank(interior), prototypes=prototypes)


def evaluate(n=512):
    rng = np.random.default_rng(92403)
    modes = np.column_stack([rng.uniform(.72, 1.20, n), rng.uniform(.11, .26, n)])
    damping = rng.uniform(.3, 1.2, n)
    index = np.arange(n)
    goal_ids = rng.integers(len(GOALS), size=n)
    noise = rng.normal(size=(n, 8, 3))
    worlds = dict(dry=generate_bank(modes), mixed=mixed_bank(modes, damping))
    result = {family: {} for family in worlds}
    for name, model in banks().items():
        prior = np.full(len(model), 1 / len(model))
        choices = []
        for g, goal in enumerate(GOALS):
            full, masked = plan_scores(model, goal, prior, False, g * 4)
            choices.append([int(np.argmax(scores[:, horizon])) for scores, horizon in
                            [(full, -1), (full, 0), (masked, -1)]])
        chosen = np.asarray(choices)[goal_ids]
        for family, world in worlds.items():
            args = (model, world, index, index, np.tile(prior, (n, 1)), GOALS[goal_ids], noise)
            long, short, masked = [rollout(*args, a)[0] for a in chosen.T]
            result[family][name] = dict(choices=choices, raw=long, utility=long.mean(0).tolist(),
                                        horizon_gain=paired(long-short), anticipation=paired(long-masked))
    for variants in result.values():
        reference = variants["physical"]["raw"]
        for values in variants.values():
            values["physical_minus_method"] = paired(reference-values.pop("raw"))
    return result


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
