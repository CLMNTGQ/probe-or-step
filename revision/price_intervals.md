# Can any price in the original range make the reading decisive?

27 December 2026 · [Development design and reporting note](price_intervals_design.md) · [Decision](../AIDR/0026-test-intervals-at-fixed-motion.md) · [Reproduction](../sweep/verify_switch.sh)

**No query out of 720 has a common price between 0 and 10 points at which reading the packet makes the arc profitable in both blocks.** The fitted selector would also decline every such pooled opportunity in range. This result is specific to the archived motion, decoder, success rule and exposed families. The [friction indexing error](../sweep/MOTOR-AUDIT.md) limits physical interpretation.

## How to read an interval

Fix the public context, free alternative and initial arc. Express the arc's advantage before paying, relative to the free option, in points. Call the three advantages F for full access, M for masked access and S for a shuffled correction. The reading is decisive when it makes a losing or tied arc win against the same free alternative for both controls. For a common nonnegative fee c the exact condition is

$$\max(0,M,S) \le c < F.$$

To require replication use the largest lower bound and smallest upper bound across blocks 320–335 and 336–351. For the selected subset, also require c strictly below the initial selector's predicted gross advantage, learned on families 256–271. A free action wins every tie. A fitted comparison uses the free choice made before seeing any evaluation data. A second, privileged check uses the better of the two free mean outcomes in each evaluation subset. The joint check requires both comparisons simultaneously. Neither mask nor shuffle changes the initial motion. The shuffle averages over permutations at the observed switching rate of the relevant subset.

## Decision range, 0 to 10 points inclusive

| Comparison, same price required | Queries with an opportunity | Queries where the selector also pays |
| --- | ---: | ---: |
| Pooled estimates | 2 / 720 | 0 / 720 |
| Both blocks separately | 0 / 720 | 0 / 720 |

Both controls and both free comparisons are required. The fitted-only and privileged-only analyses give the same counts. For the [original grid](../sweep/price_intervals/grid.csv), 72, 72, 68 and 61 queries select the arc at 0, 1, 5 and 10 points respectively. At five points, 0 of 68 selected arcs meet the criterion. All 720 queries share the same 32 evaluation families.

Both pooled exceptions target (180, −70) mm at 15 g. For tile 4 and a 10 mm radius the pooled interval is [9.375, 10.15625), intersecting the decision range at [9.375, 10]. The fitted rule declines at 9.375. For tile 11 and a 25 mm radius the interval is [5.46875, 7.8125), above the fitted cutoff of 3.125. In both cases the full and masked means tie in the second block.

## Post hoc sensitivity beyond 10 points

Of 720 queries, 28 have some nonnegative pooled interval, 12 retain one after selection. Two queries survive both blocks. Only one survives selection. Both target (180, −70) mm with a 10 mm radius. Below, each pair of bounds is the maximum masked or shuffled advantage and the full advantage. All values are points.

| Load, tile | First block | Second block | Common interval | Fitted selector pays below |
| --- | --- | --- | --- | ---: |
| 67.5 g, 3 | [39.0625, 45.3125) | [43.75, 46.875) | [43.75, 45.3125) | 43.75 |
| 120 g, 8 | [23.4375, 28.125) | [27.9052734375, 39.0625) | [27.9052734375, 28.125) | 37.5 |

The first selector declines at the exact lower endpoint. The remaining interval spans 0.2197265625 points. This is narrower than one success in a block of 64 paired slots (1.5625 points). The endpoints follow from finite counts and an analytical shuffle. Their precision conveys no statistical certainty. No additional fee is proposed. The original multi-goal requirement fails.

## How often could perfect floor identification help?

This separate check conditions on a fixed family, launch and prefix. The evaluator knows the two binary success tables for eight corrections. Under equal prior, a floor label adds 50 points exactly when both successful sets are nonempty and disjoint. Otherwise it adds zero. A fee in this calculation applies solely to disclosing the label. The result cannot bound the value of knowing the launch, changing motion or improving a suboptimal decoder.

| Historical prefix | Disjoint cases / paired comparisons | Queries above 5 points pooled | Above 5 in both blocks |
| --- | ---: | ---: | ---: |
| Forward | 1 / 46,080 | 0 / 720 | 0 / 720 |
| Arc | 88 / 46,080 | 3 / 720 | 1 / 720 |

Each query has 32 families and two launches. The repeated arc case uses 120 g, tile 2, target (180, −70) mm and a 10 mm radius. Disjoint sets occur on 6/32 and 4/32 paired starts, giving 9.375 and 6.25 points. This case differs from the surviving high-price packet case. The controls ask different questions.

## Decision and handoff

Keep the uninterrupted option and existing price grid. Stop this menu as evidence for paying to measure. A reading can still improve a correction. For a qualified simulator, first compare successful correction sets at both integration steps, especially near goal boundaries. A 5 mm drift tolerance alone cannot guarantee a stable binary decision at a 10 mm radius. Require matched movement, both packet controls and replication across goals before considering transfer.

No 50 + 70 outcome was evaluated. Synthetic corruption checks exercised all ten proposed initial options. The first choice has no target packet. The correction sees a detached, read-only 50 × 20 packet ending at 1,000 ms or no packet. Corrupting every later clock and sample through 2,400 ms left the decision unchanged. The historical 60 + 20 clock stays separate. A1, seed exclusions and the original paper remain unchanged.

## Reproduce and inspect

Run `bash sweep/verify_switch.sh` in the [archive environment](../sweep/README.md). It rebuilds the menu and all interval and identity tables from the local bank. The [tests](../sweep/test_price_intervals.py) independently reconstruct the regression by augmented least squares, verify shuffle rates, use rational comparisons and check every price and query. The [existing exhaustive test](../sweep/test_boundary.py) checks all 65,536 pairs of binary success sets.

[Summary](../sweep/price_intervals/summary.csv) · [Gross scores](../sweep/price_intervals/gross.csv) · [Fitted](../sweep/price_intervals/fitted.csv) · [Privileged](../sweep/price_intervals/oracle.csv) · [Joint](../sweep/price_intervals/joint.csv) · [Identity by query](../sweep/price_intervals/identity.csv) · [Identity summary](../sweep/price_intervals/identity_summary.csv)

The gross scores, cutoff and interval endpoints use exact integer units of 100 / 16,384 points, sufficient for a shuffle over at most 128 slots. In the interval files, lo is inclusive and hi exclusive. An interval is empty whenever hi ≤ lo, including ties. The selected upper endpoint also applies the cutoff. The summary retains the tied and inverted counts separately. Identity rows report counts out of 32 paired starts per block. Goal indices start at zero in the [common specification](../sweep/common.py).
