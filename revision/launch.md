# When the same floor requires different corrections

28 December 2026 · [Design and follow-up](launch_design.md) · [Frozen binary rule](channels.md) · [Experiment note](experiment-notes.md#launch-surface-and-packet-identity)

**Two different starts required incompatible corrections after the same arc in 203 of 46,080 paired comparisons. The archived rule solved both starts in zero of those pairs.** Even an omniscient binary message could resolve at most 30 of the 203 with the two suffixes already chosen for each query. Improving recognition alone has limited scope under this rule.

This is a development diagnostic on the exposed 60 + 20 archive with the [legacy motor mapping](../sweep/MOTOR-AUDIT.md). The [later ridge controller](switch.md), [A1](A1.md) and [50 + 70 engineering checks](resolution.md) remain separate. No learned model, simulator default, price or action set changed.

## What differs before the far tile?

Within a family we hold voltage and distance to the seam fixed. A change of launch jointly redraws pose jitter, settling duration and command delay. A change of floor holds the complete launch fixed. At a fixed goal and radius, a conflict means each state has a successful suffix but none succeeds on both. We retain all failures and A/A duplicates. Each column covers 32 families × 720 public queries × two pairs. Columns reuse the same trajectories. Counts are dependent.

| Paired comparison | Arc, change launch | Arc, change floor | Forward, change launch | Forward, change floor |
| --- | ---: | ---: | ---: | ---: |
| Conflicts | 203 | 88 | 26 | 1 |
| First packet difference at 800 / 1,000 / 1,200 ms | 203 / 0 / 0 | 24 / 53 / 0 | 26 / 0 / 0 | 0 / 0 / 1 |
| Identical packets | 0 | 11 | 0 | 0 |
| First difference before either far-tile contact | 188 | 0 | 25 | 0 |
| Different decoded bits | 53 | 31 | 19 | 1 |
| Different actions | 27 | 21 | 8 | 1 |
| Both succeed | 0 | 9 | 0 | 0 |

All 203 arc launch conflicts concern the single goal at (180, −70) mm. The first stored reading is already 800 ms into motion. This archive cannot establish whether the same information was available before moving. An exact numerical difference can come from nuisance variation and does not establish a transferable signal. The policy never receives a paired observation or contact tick.

**Follow-up after observing the zero.** For each conflict, check whether assigning the two archived bit-conditioned actions in either order could succeed on both sides. Of the 203 arc launch conflicts, 173 cannot be solved with the available actions, 24 are coverable but give equal bits, and six receive different bits in the wrong order. The first block has 10 coverable conflicts out of 76, the second 20 out of 127. For floor changes, 25 of 88 are coverable, ten receive different bits and nine are solved. The calculation grants the evaluator all outcomes. These limits apply to the saved choices only.

## Does the movement still win when the readings are exchanged?

For each pair the evaluator keeps the packet-derived actions or swaps them with equal probability. Gait feedback and the first motion are unchanged. If H states win only with their own action and L only after swapping, the actual gain over the permutation expectation is 100 × (H − L) / (2 × number of states) points. We include all 92,160 state and query combinations per prefix. The two swaps preserve different attributes and can share an interaction. Their effects cannot be added.

| Prefix | Swapped attribute | H | L | Gain in first / second block (points) | Combined gain (points) |
| --- | --- | ---: | ---: | ---: | ---: |
| Arc | Launch at fixed floor | 164 | 132 | +0.0336 / +0.0011 | +0.0174 |
| Arc | Floor at fixed launch | 193 | 66 | +0.0933 / +0.0445 | +0.0689 |
| Forward | Launch at fixed floor | 19 | 40 | −0.0022 / −0.0206 | −0.0114 |
| Forward | Floor at fixed launch | 8 | 3 | +0.0054 / 0 | +0.0027 |

An improvement on one side of a pair can occur even if both states admit a common successful action. These averages and the paired conflict test answer different questions.

At five points, **all 70 historical arc wins over forward and the fitted uninterrupted command survive either conditional permutation separately** in both evaluation blocks. At identical motion, matching the correct launch beats its conditional shuffle by more than five points in 0/720 queries across both blocks. Matching the floor does so in 2/720. Neither of those two clears both the masked and whole-block shuffle controls at that fee. No fee in the grid gives a query with strict gains against all four access controls in both blocks. The [ten-point exception](channels.md) under a whole-block shuffle fails to show a repeated reversal under either within-family swap alone. A reversal in only one block does not qualify.

[All prices, selection and goal averages](../sweep/launch/prices.csv) · [Block and goal counts](../sweep/launch/summary.csv) · [Arc records](../sweep/launch/cases_2.csv) · [Forward records](../sweep/launch/cases_6.csv)

## Decision and reproduction

On 29 December retain the payment hold. A predictor that recovers payload from sensor traces would add little to this specific decision because payload is already public. The open question concerns useful residual uncertainty **given** the initial evidence. On 2 January ask Démiurge to validate the paired corrections at both resolutions. Only on a qualified bank, record the legal pre-movement observation separately and test the extra information up to 1,000 ms on 5 January. Check whether the candidate actions cover conflicts before evaluating the sensor rule. At the 12 January review require gains across goals and blocks against both packet controls and the stronger free action. Keep forecast transfer closed.

Run `bash sweep/verify_launch.sh` from the repository root. The [scorer](../sweep/launch.py) evaluates the archived suffix table. The [tests](../sweep/test_launch.py) compare another decoder calculation and paired scorer, enumerate small permutations and action menus, and recompute the repeated price comparisons. Each case row counts 32 pairs. The columns `helped` and `hurt` count states, and `null_x2` is twice the expected successful states out of 64.
