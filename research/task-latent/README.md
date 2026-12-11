# A task-aligned conditional outcome model

The model forecasts three continuous quantities for every context, first move and continuation: worst position error and worst absolute heading error over the ten-tick dwell, and worst uprightness deficit through the deadline. The three coordinates reproduced every raw simulator score at the tested thresholds. The conditional forecast uses correlated log-Gaussian samples. The geometry is hand-designed and its distribution learned. This construction supports new tolerances around the same target at the same deadline. It does not generate a complete imagined trajectory.

The [protocol](protocol.md) fixed all three tolerance pairs. We regenerated 24 fit starts and collected 64 new independent evaluation starts, with four contact conditions and the same ten continuation choices per first move. Each reported goal uses the same 256 evaluation cases. The interval for the mean difference resamples the 64 resets, keeping goals and conditions together.

| Position / heading tolerance | Whole-trajectory PCA | Task-aligned model | Empirical Bayesian |
|---|---:|---:|---:|
| 4 cm / 15° | 136 | 139 | 155 |
| 3.5 cm / 12° | 56 | 56 | 46 |
| 4.5 cm / 18° | 205 | 231 | 229 |

The task-aligned selector gained 3.8 percentage points over PCA on average (95% paired interval +0.7 to +6.9 pp). Most of the gain came from the loosest goal, where both models chose the long roll but the task-aligned model chose better continuations. Its average difference from the empirical reference was −0.5 pp (−3.9 to +3.1 pp). The task model had lower branch-cell Brier scores than PCA under all three tolerances.

Anticipating the transient never switched the first action of the task-aligned selector on these goals. At the loosest tolerance the Bayesian selector did switch from short walking to long rolling, giving +10.9 pp versus its pose-selected first move with full continuation (interval +4.3 to +17.6 pp). Full-feedback long walking also reached 229/256. The gain against that particular short-walk comparator does not establish a probe advantage over the strongest walk.

## Reproduction

Use the [shared-menu collection instructions](../adaptation-stop-menu/README.md) with fit seeds 20000–20023 and evaluation seeds 22000–22063. Run `OPENBLAS_NUM_THREADS=1 python experiments/adaptation_sweep/task_latent.py "$DEV" "$TEST"`. The [results](results.json) include forecasts, observed values for each gesture, paired intervals and Brier scores.
