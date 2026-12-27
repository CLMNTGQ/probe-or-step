# A change in the best score can leave the best command unchanged

27 December 2026 · [Diagnostic design](resolution_design.md) · [Evaluator](../sweep/resolution.py) · [All 60 contexts](../sweep/resolution/summary.csv)

**One exposed engineering start.** At least one successful-command set changes in 22 of 60 contexts when the integration step decreases from 2.5 to 1.25 ms. In nine contexts the highest attainable success also changes. Nevertheless every context has at least one command that is optimal at both resolutions. In 28 contexts this is trivial because every correction fails at both resolutions.

| First motion | Contexts | Changed support sets | Changed best score | No shared optimum | Identity helps at either step |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | 20 | 6 | 1 | 0 | 0 |
| Pivot | 20 | 8 | 4 | 0 | 0 |
| Wait | 20 | 8 | 4 | 0 | 0 |

Each row crosses five goals with four radii. All 60 contexts reuse one launch specification. For example, after waiting, at goal (180, 70) mm and radius 25 mm, only suffix 7 succeeds on both plates at the coarse step. At the fine step every suffix fails. Suffix 7 remains optimal by tie even though its score falls from 100 to zero points. The ordering cannot certify the value of an action.

## What an evaluator can establish

The [independent check](../sweep/verify_resolution.sh) reconstructs all 180 pairs of eight-bit success masks from 144 diagnostic trajectories, including the rigid control. They match the [published labels](https://github.com/CLMNTGQ/Demiurge/blob/b702d51f29fa0d252a9340f708a3e3f25c32804d/results/stability_labels.csv) for both resolutions and all eight corrections. Command k corresponds to bit k, starting at zero. The [local copy](../sweep/resolution/stability_labels.csv) contains public engineering masks only. Both packs use the corrected friction index and original motor force timing. The experimental force refresh belongs to a separate comparison.

Let each suffix score be the mean binary success on the fast and slow supports in points. At each resolution the blind optimum is the highest of these eight scores. The perfect-identity advantage is the mean of the two separate maxima minus this blind optimum. Under this equal prior, the advantage is 50 points exactly when both successful sets are nonempty and disjoint. It was zero throughout. The calculation grants full success tables at a fixed launch. It says nothing about information a sensor could provide on launch uncertainty.

For each suffix, take its largest shortfall from the blind optimum across the two resolutions. The minimum shortfall over suffixes is the retrospective minimax regret. The column `common_optima_mask` gives every suffix with zero shortfall at both steps. Choosing one after reading the two tables is privileged. These data cannot tell us whether a policy would pick it in advance.

## Which checks remain open?

The evaluator verified contiguous ticks, 50 + 70 command schedules and identical sensor prefixes for every group of sibling suffixes. The new synthetic test changes sample 50, then corrupts every later measurement and timestamp. Only sample 50 changes the correction in that test. The [simulator implementation](https://github.com/CLMNTGQ/Demiurge/blob/b702d51f29fa0d252a9340f708a3e3f25c32804d/crossing.py) updates sensors after each 20 ms tick. Archived indices alone cannot certify physical sampling time.

Three prefixes cover only 24 of the 80 requested action sequences. A constant command matches just one of these 24, the uninterrupted direct motion. Of all 80, only eight are constant. The [Study 01 endpoint contract](https://github.com/CLMNTGQ/Physical-JEPA/blob/783606454e8a7862dad700a5ca20e2653cc728e6/sweep/pilot_contract.py) cannot provide a 1,000 ms packet and all joint correction outcomes at 2,400 ms. No transfer or first-choice evaluation follows from this audit.

The sensitivity bounds for two frozen rules were tested on **synthetic outcomes only**. They average casewise extrema before subtracting the fee once, including masked trials. They do not measure sampling uncertainty. No qualified paired bank or fitted free selector is available. Keep the payment claim on hold. After convergence, repeat the mask comparison across independent starts before using the ten-prefix menu. Keep the [A1 draft](A1.md) and [legacy price analysis](price_intervals.md) separate.

## Reproduce

From the repository root with the archived NumPy environment, run `bash sweep/verify_resolution.sh`. This checks the pinned public masks and recomputes the 60 rows. For an independent raw-trace check, the engineering evaluator alone can use `bash sweep/verify_resolution.sh COARSE FINE` with the original [reference packs](https://github.com/CLMNTGQ/Demiurge/blob/b702d51f29fa0d252a9340f708a3e3f25c32804d/SCENARIOS.md). The reader pins exact manifest digests, including source, asset, version and trace digests. A different build requires a separate audit. No simulator checkout is imported. The original 60 + 20 sweep and subsequent interval tables also reproduced with `bash sweep/verify.sh` and `bash sweep/verify_switch.sh`.
