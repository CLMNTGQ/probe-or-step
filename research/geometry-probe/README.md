# When does the exploratory step pay for itself?

All reported outcomes are **MuJoCo** measurements. The target estimand is the signed success gain of pivoting relative to advancing, under a specified feedback policy on both branches. An informative pivot and a decision to pivot because of its information are different empirical claims.

## What failed before?

[Full 32-start × 2 schedules × 2 movements × 5 continuations matrix](oracle-matrix.csv), [oracle ceilings](oracle-ceilings.csv), [offline horizon probes](audit-horizons.csv). Regenerated original choices and their outcomes agree with the archived five-way latent selector at 40 ms. On the long schedule its 0/32 selected successes become 32/32 with an oracle continuation holding its own first movement fixed. Following a direct start, B succeeds in all 32; A/C/D/E each succeed in zero. After a pivot, B succeeds in 22 and C in 7. The oracle can see all counterfactuals and is not deployable.

On the direct branch a common terminal-success probe fitted on observed training features at each horizon ranks a successful command from predicted features in 32/32 cases at 0.4, 0.8 and 1.2 s, then 0/32 at 1.6 s. Measured features at the same horizons score 25, 27, 29 and 30/32. This locates a practical diagnostic failure after the extra 0.4 s of walking. Each horizon has a different fitted probe. The sequence does not prove a unique physical cause.

## Independent geometry experiment

Eight starts (2024–2031) supply geometry labels for fitting, eight (3000–3007) for residual calibration, and eight further starts (2040–2047) supply first-movement sensor scenarios without using their terminal poses in the planner. The frozen latent model previously trained self-supervised on 24 other starts. Each branch/continuation/duration has a standardized ridge decoder with the same regularization across methods. It predicts 30 dwell coordinates (x, y and yaw for ten samples) and the minimum uprightness over the branch. All poses are expressed in the start frame. The direct baseline uses ordered fork proprioception, the fork-only control uses the same pretrained encoder, and latent geometry uses its rolled terminal representation. The reference Bayesian classifier has privileged training support labels and the same labeled starts; fixed Bayesian planning reduces to the frequency table. Its likelihood uses 20-sample gyro and joint-speed summaries and regularized linear discriminant analysis.

The residual sampler adds an entire 31-coordinate calibration error vector to the candidate's geometry prediction. Choice and valuation use disjoint even/odd calibration seeds (eight vectors per command per fold). Before the first movement, the planner marginalizes over 16 empirical fork histories at an equal support prior. This prior is common to starts: within-goal and within-schedule personalization is not evaluated. After the first movement, the adaptive controller reads the real simulated observation, and the precommitted controller executes the fixed continuation. A tie favors the first indexed candidate. Scoring uses independent held-out simulator trajectories. Minimum uprightness is retained in scoring; fall prediction accuracy is unestablished in this regime. The residual distribution is a small empirical approximation, with constant conditional dispersion per command.

The design specifies a primary contrast and two targets. It is not a time-stamped external preregistration. The test consists of 32 new seeds (8000–8031), two familiar support parameters (20/65 ms), two interpolations (35/55 ms), two durations, two first movements and five continuations: 2,560 trajectories and 256 paired comparisons per goal. Re-scoring the second target creates no independent starts. The geometry is fitted once and scored for either goal. The Bayesian reference recomputes goal outcomes on its training poses.

| Adaptive selector | Primary successes / 256 | Additional target / 256 |
|---|---:|---:|
| Direct geometry | 234 | 164 |
| Fork embedding without transition | 239 | 181 |
| Rolled latent geometry | 247 | 182 |
| Bayesian reference | 249 | 182 |

The primary paired improvement over direct geometry is 5.08 points (95% reset bootstrap 2.34 to 7.81), and over the fork-only control 3.13 (0.78 to 5.86). The comparison with Bayes is −0.78 (−2.34 to 0.78). Conditioning on one trained encoder, one fit, this action menu, two schedules and four contact settings limits inference. New actions, materials, actuation delays, noise levels and other robot embodiments require new experiments.

## Is information what makes the pivot worthwhile?

![Paired pivot advantage and forecasts](probe-gain.svg)

With the primary goal, the adaptive latent selector chooses the pivot at 2.2 s (119/128 versus 78/128 after walking) and walking at 2.6 s (128/128 versus 81/128 after pivoting). Its forecast exaggerates short-schedule probe advantage, +54.7 versus +32.0 points. At 2.2 s adaptation improves pivot outcomes by 26 cases and direct outcomes by 41. The pivot's relative advantage therefore shrinks by 11.7 points once both branches may adapt. Across both schedules, selected success rises from 221 to 247 with adaptive continuations. Replacing only the first-action forecast with its precommitment counterpart, while executing the same adaptive continuation, changes zero choices. These data show useful post-action feedback and a valuable short-schedule pivot; they do not establish that buying information motivated the first action.

At the additional goal, the sign and choices reverse across schedules. The adaptive latent rule walks at 2.2 s and pivots at 2.6 s. See [per-episode predictions and outcomes](decisions.csv), [stratified summaries](summary.csv), [paired contrasts](contrasts.csv), [branch and feedback attribution](attribution.csv), and [held-out geometric errors](geometry-error.csv). The exploratory reassignment control averages over continuation choices from all four supports of the same seed while holding the receiving support and physical first movement fixed. That control preserves marginal action frequencies, and is distinct from a pose-matched ablation of sensor transients.

## Reproduce

Use the [pinned simulator and walking assets](../microduck-sim/README.md#reproduce) and [CPU model dependencies](../world-model-v1/README.md). From the repository root:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python experiments/world_model/geometry_collect.py --rl /tmp/probe-microduck-rl --walk /tmp/probe-walk.onnx --data /tmp/geometry
python experiments/world_model/geometry_probe.py --data /tmp/geometry --out research/geometry-probe
python experiments/world_model/audit_geometry_ranks.py --data /tmp/geometry --out research/geometry-probe
python experiments/world_model/probe_attribution.py --data /tmp/geometry --out research/geometry-probe
python experiments/world_model/plot_probe_gain.py
```

## Physical checkout and next test

The [pilot](../pilot-protocol.md) remains pending. With a physical robot and external camera, measure static reference poses spanning the target and both heading extremes, sync the two clocks with shared time events, and record independent repeated resets. Export one pose CSV with session, camera_x_m, camera_y_m, camera_yaw_deg, reference_x_m, reference_y_m, reference_yaw_deg, and one clock CSV with session, robot_s, camera_s for matched pulses. The [metrology tool](../../experiments/microduck/metrology.py) fits a clock map to first/last pulses and reports the held-out interior timing errors plus pose-reference errors per session. Use the tightest intended tolerance when applying the accuracy target in the pilot. Physical latency, drift and success remain unmeasured.

The next discriminating experiment should vary the **prior uncertainty about contact before movement**, holding the target, schedule and action menu fixed. Use independent development trials to design a low-information and high-information start history, include a time-and-displacement matched probe control, and freeze policies before new simulated and physical starts. Test whether anticipating feedback changes the first decision and improves paired success with the execution policy held fixed. This is a stronger criterion than more successful continuations following a pivot.
