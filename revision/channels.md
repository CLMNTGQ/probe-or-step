# Which uncertainty can a correction packet resolve?

28 December 2026 · [Design before scoring](channels_design.md) · [Evaluator](../sweep/channels.py) · [Experiment note](experiment-notes.md#launch-surface-and-packet-identity)

**The original packet rule solves both floors in nine of 88 arc cases that require incompatible corrections.** At five points, the arc beats both free alternatives on 70 of 720 queries in both family blocks. In zero of those queries does withholding or shuffling the packet bring the arc back to a tie or loss under both controls in both blocks. The paid-information claim remains on hold.

These are post hoc development results for the [original binary decoder](../sweep/README.md), at the historical 60 + 20 fork with a [motor mapping error](../sweep/MOTOR-AUDIT.md). The [later ridge comparison](price_intervals.md), [A1 draft](A1.md) and [50 + 70 engineering comparison](resolution.md) remain separate.

## Where the information is lost

A known public query fixes load, tile pair, goal and radius. Each prefix has 720 queries and 64 paired launches per query from 32 exposed families with two starts each. Within a pair only the floor changes. We retain A/A duplicates and all failures. The 46,080 rows per prefix are dependent comparisons. They are not independent experimental draws.

| Successive condition | Arc, first block | Arc, second block | Arc, total | Forward, total |
| --- | ---: | ---: | ---: | ---: |
| Both floors feasible with no shared successful suffix | 43 | 45 | 88 | 1 |
| Distinct recorded packets | 38 | 39 | 77 | 1 |
| Different decoded bits | 16 | 15 | 31 | 1 |
| Different chosen corrections | 13 | 8 | 21 | 1 |
| Both corrections succeed | 6 | 3 | 9 | 0 |

All nine successes with the arc are for the goal (180, −70) mm. In 11 disjoint arc pairs the 60 stored sensor values are identical. In 46 more the vectors differ and the frozen decoder gives the same bit. A different bit can still lead to a common action or a failed correction. This decomposition tests a specific mechanism. A controller can improve on a poor baseline even when the two floors have a common successful action.

[Pair counts by goal](../sweep/channels/gains.csv) · [Sensor distinctions before goals](../sweep/channels/packets.csv) · [Arc records](../sweep/channels/cases_2.csv) · [Forward records](../sweep/channels/cases_6.csv)

## How much could perfect information buy?

For each query and block, the evaluator knows the eight potential outcomes of all 64 hidden states. For each group with the same message, it selects the best common suffix in hindsight. The no-message comparator uses one best common suffix for the entire block. This differs from the [earlier four-state analysis](reveal.md) which already granted family identity. The means below weight queries and blocks equally. The final column requires a strict advantage at the same query in both blocks.

| Information supplied to this evaluator | Arc gain, points | Forward gain, points | Arc queries above 5 points in both blocks |
| --- | ---: | ---: | ---: |
| Family only | 0.725 | 0.051 | 36 / 720 |
| Exact launch including family | 0.986 | 0.079 | 38 / 720 |
| Floor alone | 0.091 | 0.007 | 0 / 720 |
| Exact launch and floor | 1.082 | 0.080 | 38 / 720 |
| Original decoded bit, hindsight corrections | 0.135 | 0.027 | 0 / 720 |
| Exact recorded packet, hindsight corrections | 1.070 | 0.080 | 38 / 720 |

The additional arc gain from launch given family is 0.262 points. Floor given launch adds 0.095 points. This reconciles the earlier family-specific scores. Exact launch labels include settings shared by a family and the complete hidden start. They do not specify which physical variable is responsible. An exact-vector lookup can memorize a continuous observation. Its gain is an optimistic finite-table diagnostic with no evidence of transfer. If the family settings were already observable, counting the entire 0.986 points as new information would overstate the opportunity.

## What changes with price?

The actual policy receives three sensor samples at ticks 40, 50 and 60, decoded with the original nearest-centroid rule and archived actions. Its average arc gain is −0.018 points relative to its fitted masked correction and +0.149 relative to uniformly shuffled decisions within each query and block. The forward gains are −0.058 and +0.001 points. The expectation over permutations is computed exactly.

| Fee, points | Same arc, reading beats both controls after fee | Arc beats forward and uninterrupted after fee | Reading makes the priced arc decisive | Also selected |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 9 | 72 | 0 | 0 |
| 1 | 9 | 72 | 0 | 0 |
| 5 | 0 | 70 | 0 | 0 |
| 10 | 0 | 62 | 1 | 1 |

Every count uses the same 720 queries with strict gains repeated in both blocks. In the first column of results, only the reading is charged. The last three columns charge for the arc once, even when masked or shuffled. The evaluator takes the stronger of the fitted direct and uninterrupted options on each block. The original selector uses its fit-only forecast against direct. Every positive same-motion case and the single decisive arc case target (180, −70) mm. When averaging the five goals first, both information tests have zero wins among 144 cells at every fee. [Prices by goal and aggregation](../sweep/channels/prices.csv)

**One ten-point exception.** At 15 g, tile 11, goal (180, −70) mm and radius 25 mm, the arc scores 89.0625% and the stronger free option scores 76.5625% in both blocks. Charging ten points leaves +2.5. Masked success is 79.6875% and 84.375%, shuffled success 82.6660% and 84.0820%. Both controls lose after the same arc charge. Access alone adds only 9.375 and 4.6875 points against masking, below the ten-point price. A reading can tip the balance of a priced movement even when buying that reading on an otherwise free identical movement would lose. This isolated historical exception fails the cross-goal criterion. It does not reverse the separate result for the later ridge controller.

## Next decision

At the 29 December review retain three separate checks. First establish hidden alternatives under the information already available to the first decision. Then measure whether permitted sensors distinguish the alternatives that matter. Finally require the reading to change a useful correction after cost against masked, shuffled and free controls. On a qualified bank, separate variation in the initial body state from the floor using matched launches and nuisance controls. Keep the 1,000 ms packet cutoff. Do not select a new target or fee using the exceptional query. The 2, 5 and 12 January reviews depend on numerical qualification, a stable branch menu and independent starts. A contact alone does not establish that the permitted packet improves action choice.

Run `bash sweep/verify_channels.sh` from the repository root. The [tests](../sweep/test_channels.py) include exhaustive two-action checks, an exact shuffle comparison and a second scorer for all 2,880 block records. In each record the oracle columns and the active, masked and fixed columns count wins out of 64. Divide `shuffle_x64` by 64 to obtain its expected number of wins. The five disjoint-pair columns count pairs out of 32. No training, new seed, forecast transfer, hardware result or confirmation.

[Follow-up at a fixed floor](launch.md) compares two launches within each family, times the first differences, checks the coverage of the archived actions and tests both conditional swaps.
