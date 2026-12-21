# Does another 100 ms make the exploratory movement worthwhile?

21 December 2026 · Development 1B · [Design before the new simulation](https://github.com/CLMNTGQ/probe-or-step/commit/a4834d7204675f4ffcef6c89688f279773b25aa3) · [Manifest](correction_manifest.json) · [Reproduction and data dictionary](correction_data.md) · [Prior failure](CALIBRATION.md)

**Only two of 32 walking starts acquire a useful conflict between corrections.** Both require the negative yaw pulse. With a free matched wait available, a planner given the entire outcome table changes from a free action to a probe on one start on the coarse grid and two on the fine grid. The policy using available history selects neither opportunity. Its net performance falls on both grids when the command lasts longer. Keep [A1](A1.md) as the draft primary and hold movement selection at development.

## What was held constant?

The articulated MicroDuck runs in MuJoCo on a firm floor. After a shared 45-tick approach, the same history can precede yaw gain 0.6 or 1.4 with equal probability. The unknown quantity in this study is the response to a turn. In [Physical-JEPA](https://github.com/CLMNTGQ/Physical-JEPA/blob/main/research/projection-audit.md) the material of a second floor tile changes instead.

Use the original 32 fitting starts and 32 validation starts. Compare direct continuation, five ticks of zero twist, or a five-tick yaw pulse of ±1 rad/s before gain. The wait and pulse each last 100 ms. Only a signed pulse costs 0.05 and can supply one bit. Preserve the same charge with the bit masked. The direct branch retains normal gait feedback. The matched wait controls for the time occupied by the probe. It does not give the planner another observation.

Test every ordered pair of four commands and a nine-command refinement. Keep the first correction at 600 ms. Repeat the second command for either 600 or 700 ms. This changes execution time without adding a choice. Keep the final 500 ms hold. All ten final samples must stay within 10 mm of the target (150, 40) mm and 10° of the 25° heading. Minimum upright alignment must reach 0.5 throughout. The windows are alternatives on the same starts. Neither the new window nor the grid refinement supplies independent evidence.

## When can a reading matter?

For a fixed movement, let the two sets contain the suffixes that meet all three constraints in each gain state. If one set is empty, the paired planner can already pick a successful plan whenever one exists. If the sets intersect, one plan solves both gains. Only **two nonempty disjoint sets** let a gain reading improve this planner's continuation. With equal priors and a binary packet, its fixed-action value in that case is half the absolute difference in the two probabilities of bit one. A perfect bit is then worth 0.5 before comparing motions. The free arms have no packet. The controller facing additional reset uncertainty can behave differently.

![Every movement and window on the same 32 validation starts](correction.png)

At 1.2 s, four coarse starts and six fine starts have a shared solution after the negative pulse. The remaining starts lack a feasible solution in at least one world after either pulse. At 1.3 s the two disjoint cases are new and every earlier common solution after a signed pulse is lost. No positive pulse has a successful correction in both worlds at either duration. The orange direct entries are informative about *physical feasibility* only. The direct action is not given a packet.

### Separate physical constraints

Each cell counts starts out of 32 with at least one correction after either signed pulse. A separate command or sign can attain each marginal constraint. The last column requires one and the same trajectory to meet all three. [All per-movement counts and failed branches](correction_geometry.csv) · [Hexadecimal success and failure masks](correction_masks.csv).

| Correction | Plans | Gain | Position | Heading | Upright | Joint |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.2 s | 16 | 0.6 | 30 | 19 | 32 | 15 |
| 1.2 s | 16 | 1.4 | 32 | 32 | 32 | 32 |
| 1.3 s | 16 | 0.6 | 14 | 31 | 32 | 9 |
| 1.3 s | 16 | 1.4 | 12 | 32 | 32 | 12 |
| 1.2 s | 81 | 0.6 | 31 | 21 | 32 | 16 |
| 1.2 s | 81 | 1.4 | 32 | 32 | 32 | 32 |
| 1.3 s | 81 | 0.6 | 14 | 32 | 32 | 12 |
| 1.3 s | 81 | 1.4 | 12 | 32 | 32 | 12 |

Longer turning helps meet the low-gain heading condition but makes the position condition much less attainable. The number of validation starts without any successful branch, even counting free actions and either world, rises from zero to four on the coarse grid and three on the fine grid.

![Four verified MuJoCo replays of the first validation start and their final approach](correction_example.jpg)

For illustration, the first validation reset uses negative yaw and correction pair (0, 3). The high-gain miss shrinks from 13.63 to 10.71 mm, still outside the 10 mm tolerance. The low-gain heading error increases. The frames are reconstructed from the physical states. [Rendering and credits](correction_data.md#regenerating-the-raw-walking-data).

## Does the movement change?

Maximize expected success minus the movement fee with the bit masked and allowed. Compare the selected movements, breaking ties in the order direct, wait, positive, negative. A switch below starts with a free action and ends with a paid one. Other movement changes are counted separately in [the complete results](correction_summary.csv). The perfect column gives the number of such switches if every paid observation reveals the gain. Scores are in **net points** (100 times utility). Access is the allowed score minus the masked score within a window. Standard errors use the 32 paired starts.

| Window | Plans | Wait | Switches | Perfect | Paired score with access | Paired access gain | History policy score with access | History policy access gain |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.2 s | 16 | No | 0 | 0 | 61.56 | 0.00 | 46.09 | +0.63 |
| 1.2 s | 16 | Yes | 0 | 0 | 63.13 | 0.00 | 46.25 | +0.78 ± 1.62 |
| 1.3 s | 16 | No | 0 | 0 | 46.09 | +3.13 | 23.28 | 0.00 |
| 1.3 s | 16 | Yes | 1 | 1 | 46.56 | +2.97 ± 2.07 | 37.50 | 0.00 |
| 1.2 s | 81 | No | 0 | 0 | 69.22 | 0.00 | 49.22 | +0.94 |
| 1.2 s | 81 | Yes | 0 | 0 | 69.38 | 0.00 | 49.38 | +2.34 ± 2.12 |
| 1.3 s | 81 | No | 2 | 2 | 47.66 | +2.81 | 22.81 | 0.00 |
| 1.3 s | 81 | Yes | 2 | 2 | 48.13 | +2.81 ± 1.96 | 37.50 | 0.00 |

For walking, each paired movement change was a free-to-paid switch. On the coarse grid without waiting, both useful negative pulses were already selected without a reading. The 3.125 points there come entirely from different continuations. With waiting available on the fine grid, using the reading on a fixed selected action contributes 3.125 points and changing the masked action costs 0.3125 points. This leaves 2.8125 points.

The history policy estimates the joint table from four nearest fitting histories with the same approach command. At 1.2 s with waiting, it changes movement on five starts on each grid. It can correct mistakes specific to its uncertain history estimate even where the paired planner needs no bit. At 1.3 s it chooses direct on 19 starts and wait on 13, with no paid pulse. [Paired changes across windows](correction_changes.csv) give **−8.75 ± 4.25** points for this policy on the coarse grid and **−11.88 ± 4.53** on the fine grid. The paired planner also loses 16.56 and 21.25 points respectively. A positive information value inside one window does not justify lengthening the command.

## What happens on the two exceptional starts?

Both starts have a negative-pulse bit of zero at low gain and one at high gain. The following post hoc check reruns the first successful coarse correction from each world under both gains with no intermediate state restoration. Each cell gives the maximum position error in mm and heading error in degrees. All eight outcomes match the original integrations exactly.

| Validation row | Correction indices | Gain 0.6 | Gain 1.4 |
| ---: | --- | --- | --- |
| 8 | (0, 0) | **8.60 / 9.90 pass** | 11.46 / 4.27 fail |
| 8 | (1, 0) | 15.76 / 14.64 fail | **6.62 / 2.45 pass** |
| 20 | (0, 2) | **9.89 / 9.64 pass** | 13.21 / 8.96 fail |
| 20 | (1, 0) | 10.83 / 10.66 fail | **5.88 / 2.68 pass** |

On the fine grid with wait, both rows switch from direct to negative, increasing conditional net value from 0.50 to 0.95. The history policy waits on row 8 and continues directly on row 20. On the coarse grid row 8 switches from wait and row 20 already chooses the negative movement. The two successful low-gain examples lie close to at least one tolerance. No threshold was relaxed. [Replayed errors](correction_cases.csv) · [All decisions](correction_rows.csv).

## Integrity, transfer and decision

- The fine bank includes 64 starts × 2 gains × 4 movements × 81 ordered pairs × 2 windows = **82,944** walking branches. All 31,104 original errors, input histories and pulse observations matched the archive. The four split boundaries supplied 128 uninterrupted trajectory checks. No extra replay adds a start. A validation indexing error initially transposed the movement and gain axes. The corrected run checks the original ordering exactly.
- [Timing and saturation](correction_timing.csv) confirm 0 or 100 ms of movement, 600 ms for the first command, 600 or 700 ms for the second and 500 ms of hold. No PWM bound or requested torque above the MuJoCo limit occurred over 454,118,400 motor-substeps counted across complete branches after the approach. This checks actuator bounds only. The controller need not track the commanded velocities perfectly.
- The separate analytic pushing control retains **88/256** and **91/256** free-to-paid switches. Perfect readings give the same switch counts, with 90 and 92 total changes including redirections. Rest is invariant to waiting in this control. The original two-task screen remains failed.
- The prospective stopping condition of zero opportunities is not met. The two opportunities are rare, depend on the command grid for movement selection and bring no net access gain to the history policy at 1.3 s. Keep the original duration as a control. Do not select a third duration, train a new selector or infer a world-model advantage from these exposed starts. Review fixed-motion measurement purchase in 2B separately. No independent confirmation, hardware inference or replacement of A1 follows.
