# Does anticipating feedback improve the first movement?

We trained a small categorical recurrent state-space model on simulated MicroDuck proprioception and measured both first movements from the same held-out starts. The walking policy is Pollen's frozen velstand. The primary goal remains 15 cm forward, 4 cm left and a 25° turn, with tolerances of 4 cm and 10°. This is a task-specific RSSM adapted from the [DreamerV3 approach](https://github.com/danijar/dreamerv3), implemented in PyTorch. It is not the full Dreamer agent, an official checkpoint, or evidence of state-of-the-art performance.

## The decision that changed

Both schedules begin with 0.5 s of walking or pivoting and end with 0.5 s at zero command. Between them the robot walks and turns for either 1.2 or 1.6 s. The scheduled stop changes alongside the deadline. The original three continuations are A/B/C. The five-action experiment adds D (0.31 m/s, 0.30 rad/s) and E (0.16 m/s, 1.15 rad/s). The two original training surfaces, 20 and 65 ms, are settings of the MuJoCo contact solver. Each cell below covers the same 32 fresh starts on each of those two supports. Deltas are pivot minus direct for each method's downstream controller.

| First-action rule | Short: forecast / observed (pp) | Short: chosen successes | Long: forecast / observed (pp) | Long: chosen successes |
|---|---:|---:|---:|---:|
| Always direct, fixed continuation | — | 19/64 | — | 64/64 |
| Training frequency table | +38.2 / +28.1 | 37/64 | −41.2 / −40.6 | 64/64 |
| Bayesian reference | +51.4 / +54.7 | 62/64 | −23.6 / −29.7 | 64/64 |
| RSSM with advance commitment | +39.9 / +28.1 | 37/64 | −36.3 / −51.6 | 64/64 |
| RSSM with feedback | +43.9 / +21.9 | 37/64 | −30.5 / −37.5 | 64/64 |

All four adaptive first-action rules selected pivot at 2.2 s and forward at 2.6 s on every test start. On the short schedule, the feedback RSSM and Bayesian controller both chose C after pivoting on the 20 ms support (32/32). On the 65 ms support the RSSM also chose C (5/32), whereas Bayes chose D (30/32). With just A/B/C, both selectors obtained 37/64 short and 64/64 long. For five options, the short-schedule RSSM minus Bayesian selected success difference is −39.1 pp (95% paired seed-bootstrap interval −46.9 to −29.7). The observed short-schedule within-RSSM branch difference is +21.9 pp (95% interval +9.4 to +34.4).

At the held-out intermediate setting (40 ms), both achieved 29/32 short and 32/32 long. Even there the RSSM's long-schedule forecast (−30.5 pp) differed substantially from its observed branch gain (−81.25 pp). Correct action ranking can coexist with poor quantitative forecasting. A static rule depending only on schedule reproduces the first-action decisions here. The test does not establish an individual-start benefit, physical transfer, or an advantage from imagining feedback.

## Sources and evaluation

* 1,280 train trajectories (32 reset seeds), 320 development (8), and 1,920 test (32). The collector additionally replayed archive seed 1000 and checked all twelve original branches against their recorded signals and final poses. This verification seed is excluded from fitting and scoring. Menus are nested rescorings. Counts, supports, durations and random seeds are in [design.json](../../experiments/world_model/design.json).
* Each compressed NPZ contains the complete 50 Hz warm-up history, per-branch signals, simulator pose and integer keys (contact time constant in ms, first branch index, continuation index, walking ticks). Sensor columns are simulation time, three high-level commands, gyro xyz, 14 relative joint positions and 14 joint velocities in walking-policy order. Pose is start-relative x/y/yaw and trunk uprightness. Short sequences have trailing NaNs. Ground-truth pose is used for terminal supervision and scoring; support labels are used by the Bayesian reference during fitting. The RSSM receives neither. Training-only normalization is frozen.
* The RSSM uses 32 recurrent units, four groups of four categorical latents, a GRU transition, observation decoder and binary goal-success head. It models transitions at primitive boundaries using 50 Hz channel means and standard deviations, discarding within-phase ordering. A duration-tagged command represents the continuation and the fixed final hold. Training combines reconstruction, balanced KL with a floor, and success losses on posterior and prior endpoint states. Development loss selected epoch 75 of 75. One fit seed only.
* Before reading branch-specific measurements, the planner imagines 24 early observations for each branch. The feedback version can choose a continuation per observation. The blind version chooses one across the same samples. Each candidate uses 24 terminal latent draws. A fresh set values the selected actions. The deployed feedback continuation uses the recorded early observation. The blind ablation removes contingent continuation in planning and execution jointly. Input/output probabilities are offline reconstructions; no real-time inference budget or hardware latency has been validated.
* [Three-action decisions](paired-decisions-3.csv) and [five-action decisions](paired-decisions-5.csv) include both pre-action probabilities, each branch's continuation and measured outcome, and success following the first-action rule. [Three-action summary](summary-3.csv) and [five-action summary](summary-5.csv) include paired bootstrap intervals over starts conditional on this fit. The equal-weight Bayesian support prior is frozen even on the unseen setting. In the always-direct row the probability columns describe the underlying table; the selector ignores them.

## Reproduce

Use the [pinned robot, BAM and walking-policy setup](../microduck-sim/README.md#reproduce) with Python 3.12. Run from the repository root. CPU PyTorch used for the published checkpoint was 2.15.0+cpu. The collector can partition each split across processes with --shards and --shard. Dataset hashes cover the files generated for this run.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m pip install torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu
for part in train development test; do
  python experiments/world_model/collect.py --rl /tmp/probe-microduck-rl --walk /tmp/probe-walk.onnx --output /tmp/duck-sequences --part "$part"
done
# Optional archive consistency check; also regenerates training shard 0.
python experiments/world_model/collect.py --rl /tmp/probe-microduck-rl --walk /tmp/probe-walk.onnx --output /tmp/duck-sequences --part train --shards 32 --shard 0 --verify research/microduck-sim/rollouts.jsonl.gz
manifest="$PWD/research/world-model-v1/sequences.sha256"
(cd /tmp/duck-sequences && sha256sum -c "$manifest")
python experiments/world_model/experiment.py fit /tmp/duck-sequences /tmp/duck-fit
python experiments/world_model/experiment.py evaluate /tmp/duck-sequences /tmp/duck-fit
```

To evaluate the published weights without refitting, copy [rssm.pt](rssm.pt) into the evaluation output directory before running the evaluate command.

## Physical pilot

[Allocation and blank capture log](physical-pilot.csv) and [hardware protocol](../pilot-protocol.md). The schedule uses five complete blocks across three planned days, randomization seed 7419, randomized backing order per block and randomized command order within backing. Use the original A/B/C menu and 2.6 s schedule for this fixed-command feasibility pilot. Record actual camera and robot log paths, battery voltage, interventions and metrology status. The simulation reversal motivates a separate short-schedule test; that condition is outside this 60-run pilot. No physical trials have been run.
