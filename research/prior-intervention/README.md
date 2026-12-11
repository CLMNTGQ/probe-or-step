# Does knowing the support change whether MicroDuck probes?

We froze the [design before collecting test trajectories](https://github.com/CLMNTGQ/probe-or-step/blob/cbef1ab90772a6db1995f6f36281160f11263c71/research/prior-intervention/design.json). The primary question at a fixed goal and schedule was whether a previous sensor observation changes the **benefit of anticipating feedback at the first decision**, with adaptive execution held constant. All measurements are from MuJoCo.

![Intervention and crossed forecast rules](design.svg)

## Experiment

64 reset pairs (9000–9063) × two supports × two first movements × five continuations × two schedules = 2,560 current task trajectories. A separate 64 paired resets (10000–10063) supply 128 previous walks. The classifier sees 20 samples of gyro and joint speed from each 0.5 s previous walk. The current trial starts from the same saved state in every information condition. The matched preview shares a backing with the current trial; it has a different reset. The masked and known-independent previews leave the prior at 1/2. For the independent control we integrate exactly over the two equally probable previous backings. That equality to the masked forecast is a software check by construction.

Training and calibration allocations, goal, candidate actions, model checkpoint, schedules and geometry scoring are inherited from the [geometry experiment](../geometry-probe/README.md). Only the history used to initialize the *prior* changes. The geometry selector uses the prior when weighting imagined branches and picking a committed continuation. Its adaptive terminal decoder uses current-motion features without fusing that prior a second time. The classical comparator also updates the prior with current sensor likelihoods at execution. Each forecast rule can be crossed with either execution policy. The switched rule comparison always uses the same physical pair and same adaptive execution.

## Results

The cue classified all 128 preview-support cases correctly. The frozen primary interaction was **0 percentage points**, with every reset contributing zero. In both channels, both rules picked pivot in all 128 short episodes and walk in all 128 long episodes. The score for adaptive execution was 118/128 short after pivot and 128/128 long after direct motion. This restriction held for both geometry and Bayesian planners. A degenerate paired bootstrap interval reflects the constant sample contrast; a one-sided 95% upper bound on the chance of any first-action switch per independent reset pair is 4.57% for this frozen system and distribution.

| 2.2 s, fixed pivot branch | Masked preview | Matched preview |
|---|---:|---:|
| Choose continuation before pivot | 82/128 | 122/128 |
| Choose continuation after pivot | 118/128 | 118/128 |

Knowing the support strongly changed the value of the *continuation information*. For the matched geometry controller, waiting for the pivot trace actually lost four successes relative to its preview-conditioned fixed continuation. A controller trained to fuse both histories might behave differently. The preview here is an available previous trial; no cost of collecting it was charged within the current deadline.

![Example preview, posterior distributions, and prior response](prior-response.svg)

The last panel is a post hoc structural check. For the geometry selector the adaptive continuation at a given sensor trace stays fixed as the support prior changes. Let d0 and d1 denote endpoint forecast advantages. The fitted adaptive gain is (1−q)d0+q d1. The endpoint gains are +14.06 and +95.31 points short and −79.69 and −10.94 points long. Neither duration admits a sign reversal on the full prior interval. This is a property of the fitted model and this menu. It does not extend to prior-dependent adaptive continuation rules in general, prove the true physical gains have these signs, or certify the committed forecast. Direct paired scoring tests the committed versus adaptive first-action decision separately.

[Decisions and paired outcomes](decisions.csv.gz) · [Effects by reset](effects.csv) · [Condition summaries](summary.csv) · [Preview estimates](preview.csv) · [Endpoint calculations](endpoints.csv)

## Reproduction

Use the [previous pinned simulator and CPU environment](../geometry-probe/README.md#reproduce) and keep its fit, calibration and scenario NPZ files in the same data directory. The prior collector accepts sharding with --shards and --shard.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python experiments/world_model/prior_collect.py --rl /tmp/probe-microduck-rl --walk /tmp/probe-walk.onnx --data /tmp/geometry
python experiments/world_model/prior_intervention.py --data /tmp/geometry
python experiments/world_model/plot_prior_intervention.py --data /tmp/geometry
```

## Next design gate

Use development resets exclusively to compare an equal-duration weight-transfer probe, the current pivot and ordinary walking. Measure physical displacement and feedback quality for each, and test whether a **prior-conditioned continuation** produces a disagreement between committed and adaptive first-action forecasts at the same goal. Require a reproducible disagreement with a meaningful success margin across development resets before freezing a new probe; if none qualifies, report the range tested. Then run the same paired anticipation endpoint on independent starts with no redesign. Track reset variation and onboard planning time in the [physical pilot](../pilot-protocol.md). Physical metrology and trials require the robot and external camera.
