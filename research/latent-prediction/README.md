# Does an action-predictive latent improve control?

All numbers below are simulated. The 32 fresh reset IDs (6000–6031) each cover three support settings, two first movements, five continuations and two schedules, giving 1,920 exhaustive trajectories. The 40 ms support is a held-out interpolation in the contact solver; 20 and 65 ms are the training settings. Methods share these test trajectories, commands, goals and success criterion. Hardware trials remain pending.

## Localizing the RSSM error

On the short schedule after a pivot, compare C and D using the same readout on the predicted terminal state and on a terminal state filtered using actual terminal proprioception. Actual-future scoring is an offline diagnostic. The native head consumes categorical samples; a second ridge readout consumes posterior/prior probability coordinates concatenated with recurrent features and averaged across particles. That ridge is trained only on observed terminal representations from the original training starts, then frozen. The two heads therefore also differ in access to distributional information.

| Terminal representation and reader | 20 ms | 65 ms | 40 ms |
|---|---:|---:|---:|
| Predicted, native | 32/32 | 13/32 | 31/32 |
| Observed, native | 32/32 | 23/32 | 32/32 |
| Predicted, linear | 32/32 | 30/32 | 31/32 |
| Observed, linear | 32/32 | 30/32 | 32/32 |
| Linear C/D readout directly after pivot | 32/32 | 29/32 | 32/32 |

Both filtering the true terminal sensors and changing the reader improved the native result on the soft setting. The linear reader shows that the RSSM's predicted future retains decision-relevant information on this restricted task. Finite particles, probability versus sampled coordinates, readout training and transition quality prevent a unique causal attribution.

## Self-supervised models and five-way planning

Train on 24 original starts (2000–2023) without success, pose or support labels in either representation loss. A 20-tick time-ordered window of 31 gyro/joint channels enters a shared encoder architecture. The action-conditioned predictor steps across the first motion (0.5 s), successive commanded walking intervals (0.4 s) and final hold (0.5 s). The latent objective targets a moving-average future encoder; the observation objective predicts the standardized future window using an additional linear decoder. Both use the same encoder and transition capacity, seeds, training data, steps and variance/covariance regularization. The reconstruction head adds training parameters. A separate logistic success reader fits actual terminal latents from eight disjoint labeled starts (2024–2031). Published V1 and classical baselines used 32 labeled starts. This compares deployed systems at equal test action budgets, not equal training-label budgets.

The deterministic planner rolls each candidate sequence from the common start, compares predicted success, then reranks continuations after observing the actual first movement. The alternative first-action planner adds the 48 empirical fork-prediction residuals per branch from the unlabeled training pairs, evaluates five possible continuations per residual, and averages their maximum scores. Continuation transitions are deterministic conditional on the fork. This residual approximation allows multiple possible intermediate observations, without a learned probability model for the entire trajectory.

| Selected successes, two familiar supports | 2.2 s | 2.6 s |
|---|---:|---:|
| Always direct | 18/64 | 64/64 |
| Empirical table | 44/64 | 64/64 |
| Bayesian | 62/64 | 64/64 |
| RSSM with feedback | 44/64 | 64/64 |
| Predict future observations | 0/64 | 1/64 |
| Predict a future latent | 16/64 | 0/64 |
| Predict a future latent, multiple fork hypotheses | 34/64 | 0/64 |

On the long schedule both realized branches of the deterministic latent selector had zero successes on the familiar settings: changing the first-action rule alone cannot rescue its continuation choices. A horizon-specific linear reader restricted to C/D had a different task and more targeted supervision. On the soft setting at 0.4 s after the pivot, it obtained 31/32 using observed features and 30/32 using predicted features. At 1.7 s the corresponding results were 23/32 and 30/32. The latter is not evidence that predicted terminal states are more accurate. Each horizon's reader was fitted separately, and binary decision success measures ranking rather than state fidelity.

The first-step latent error rose by 1.93 units when cycling through the wrong walking commands, with a clean fork representation's mean coordinate SD of 0.42. These checks show variation and action sensitivity; they do not establish invariance to sensor noise. With Gaussian perturbations (SD 0.5 training-channel SD) in the warm-up and first-motion inputs, deterministic latent successes were 20/64 short and 7/64 long on the familiar settings. The physical contact experiment and these offline sensor perturbations change different variables; the latter never changes underlying trajectories. No fall according to the simulated trunk criterion occurred in the 1,920 branches. Single-thread timing covers only deterministic pre-action scoring on this CPU, with preloaded command tensors, after warm-up; it excludes sensing, robot communication, the particle planner and physical actuation.

## Artifacts

* [Policy comparison and seed-bootstrap intervals](selector-summary.csv), [new-model paired predictions and outcomes](decisions.csv), [original baselines on the same starts](paired-decisions-5.csv).
* [RSSM diagnostic](rssm-terminal.csv), [horizon-by-horizon probes](horizons.csv), [command permutation and representation spread](controls.csv), [host CPU latency](latency.csv).
* Weights and frozen logistic readers are the .pt and .npz files in this directory. The fitted networks use one training initialization. Decision regret in the summary is the empirical best fixed first branch per reported condition minus selected success, with each method's own continuations. It is not a per-episode clairvoyant oracle.

## Reproduce

Use the CPU environment and pinned upstream assets from the [V1 experiment](../world-model-v1/README.md). Place original training sequences and fresh test sequences in the same data directory for the baseline runner. Its output directory needs the original RSSM checkpoint. The four scripts read and write local files only.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python experiments/world_model/collect_latent_test.py --rl /tmp/probe-microduck-rl --walk /tmp/probe-walk.onnx --output /tmp/duck-sequences
mkdir -p /tmp/latent-out
cp research/world-model-v1/rssm.pt /tmp/latent-out/
python experiments/world_model/compare_latents.py --data /tmp/duck-sequences --output /tmp/latent-out
python experiments/world_model/latent_prediction.py --data /tmp/duck-sequences --test /tmp/duck-sequences --output /tmp/latent-out
python experiments/world_model/report_latents.py --test /tmp/duck-sequences --output /tmp/latent-out
```

The [physical pilot schedule](../world-model-v1/physical-pilot.csv) remains allocated across three days. Its fixed continuations characterize variation and sensing on hardware; it cannot measure five-way adaptive selection. Collect synchronized sensor, command and external pose logs on the robot before estimating transfer or onboard latency.
