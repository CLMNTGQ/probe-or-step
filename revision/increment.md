# Does a later reading resolve a new choice?

28 December 2026 · [Design before scoring](increment-design.md) · [Initial evidence at 800 ms](launch.md) · [Menu limits](menu-capacity.md)

**The last arc reading changed 1,259 actions and produced 107 more successes. Yet in every query and block, exchanging that reading among states with identical earlier observations preserved the expected success count.** Allowing a different optimal choice for every newly distinguishable history also added zero successes. The fixed decoder benefited from the sample. The evidence for a new distinction worth paying for stops here.

## What was held fixed?

The historical movement lasted 1,200 ms, followed by 400 ms of correction. The first stored sample at 800 ms already reflects motion. There is no settled observation before movement. We kept feedback, timing, outcomes and the two archived choices per query fixed. At the same decision time, the original linear rule received one, two or three samples of 20 sensor values. Withheld coordinates contributed zero to the centered score. We reconstructed the decoder from its original fitting families 256–271. Full access reproduced all archived active scores by query and block. Duplicated floor controls produced no bit changes.

The two exposed blocks, 320–335 and 336–351, each contain 64 states per query from 16 families, two launches and two floor slots. Three loads, 12 tile pairs, five goals and four radii give 720 queries. Counts below cover 92,160 state and query combinations per movement and contrast. Repeated states across goals and radii are dependent. The two shorter contrasts share observations with the longer one.

| Movement | Readings available through (ms) | Actions changed | Recovered | Lost | Gain over earlier rule (points) | Gain over conditional exchange (points) | Extra optimal successes |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Arc | 800 → 1,200 | 2,810 | 328 | 117 | +0.2289 | +0.0363 | 19 |
| Arc | 800 → 1,000 | 2,419 | 247 | 143 | +0.1128 | +0.0195 | 19 |
| Arc | 1,000 → 1,200 | 1,259 | 159 | 52 | +0.1161 | 0 | 0 |
| Forward | 800 → 1,200 | 2,134 | 68 | 10 | +0.0629 | +0.0027 | 0 |
| Forward | 800 → 1,000 | 1,670 | 30 | 9 | +0.0228 | +0.0005 | 0 |
| Forward | 1,000 → 1,200 | 1,480 | 48 | 11 | +0.0401 | 0 | 0 |

## How much can the comparison detect?

For each query and block, group states by exact equality of every earlier sensor coordinate. Exchange the additional readings uniformly inside each group. The expected count for each saved correction is its success count in that group multiplied by the fraction assigned to it by the later rule. Summing gives the expected score without using the particular assignment of later readings to states. For the arc from 800 to 1,200 ms, the gain over this control is +0.0391 and +0.0336 points in the two blocks. The corresponding gains over the earlier decoder are +0.2604 and +0.1975 points.

A second evaluator knows the outcomes and chooses the better of the two saved actions for each group. Its score rises from 21,461 at 800 ms to 21,480 at 1,000 ms and stays there. This is the best attainable score with one choice per exact history on this finite table. The difference between optima can be smaller than the improvement of a weak earlier rule. No action table was fitted or deployed.

There is little common support at the final comparison. Over 4,608 arc states before repeating goals and radii, 1,177 of 2,568 groups at 800 ms split by 1,200 ms. Only 33 of 3,712 groups at 1,000 ms split with the last sample, covering 66 states. Forward splits 275 of 2,799 groups at the last sample. Exact floats can identify individual launches. Singleton groups contribute no conditional contrast. The zero result applies to this table at archived precision and cannot rule out value at new starts, under measurement noise or with other actions.

## Price and decision

For extra readings, require a strict advantage in both blocks at the same query. The four controls are the earlier rule, the conditional exchange, the archived separately fitted blind choice and an unconditional exchange across the block. The latter two repeat the historical whole-packet comparisons. Prices below apply to access alone.

| Arc from 800 to 1,200 ms | Beats earlier / 720 | Beats conditional / 720 | Beats both / 720 | Beats all four / 720 | Optimal gain above fee / 720 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 points | 22 | 12 | 7 | 3 | 1 |
| 1 point | 22 | 4 | 4 | 1 | 1 |
| 5 points | 6 | 0 | 0 | 0 | 0 |
| 10 points | 4 | 0 | 0 | 0 | 0 |

All four-control successes are confined to goal (180, −70) mm. Equal averaging over goals leaves three of 144 cases at zero and none at a positive fee. From 800 to 1,000 ms only one query clears all four controls at zero. The last sample alone and all forward contrasts clear none at any fee.

Separately, charge once for the arc against the stronger of full forward and the fitted uninterrupted command. Of 70 five-point wins, 66 survive seeing only the first sample and 69 survive seeing the first two. No loss or tie repeats in both blocks among those 70. At ten points, 62 win and two reverse with only 800 ms visible, one with 1,000 ms visible. These reversals also occur among the original fit-only selections. No ten-point access comparison clears all controls.

**Keep the paid decision on hold on 29 December.** Even accurate prediction of the public payload by Physical-JEPA would leave the incremental decision question open. Require a gain over the legal earlier observations at unchanged motion, generalizing across goals and blocks. On 2 January ask Démiurge to validate corrected paired branches at both resolutions. Only if qualified, the 5 January design should separate pre-movement readings from legal observations through 1,000 ms on independent starts. Review model transfer separately on 12 January. Tick 60 is unavailable at the 50 + 70 fork. This development audit uses the [legacy motor mapping](../sweep/MOTOR-AUDIT.md). No new trajectory, training, selection, confirmation or change to A1.

## Reproduction

Run `bash sweep/verify_increment.sh` from the repository root. [Tests](../sweep/test_increment.py) independently score truncated distances and outcomes, enumerate small permutations, distinguish redundant from informative signals and check strict comparisons. The [scorer](../sweep/increment.py) exports [prices by goal](../sweep/increment/prices.csv), [packet groups](../sweep/increment/packets.csv) and block records for [800 → 1,200](../sweep/increment/cases_40_60.csv), [800 → 1,000](../sweep/increment/cases_40_50.csv) and [1,000 → 1,200 ms](../sweep/increment/cases_50_60.csv). Prefix 2 is arc and 6 is forward. Each row scores 64 states. Divide `conditional_num` by `denominator` and `shuffle_x64` by 64 to recover expected success counts.
