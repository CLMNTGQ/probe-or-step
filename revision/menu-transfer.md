# Does a three-action correction set carry over to other families?

28 December 2026 · [Protocol](menu-transfer-design.md) · [Earlier ceiling](menu-capacity.md) · [Code](../sweep/menu_transfer.py)

**Three choices do not reliably recover the full perfect-information ceiling.** Selecting sets using only the 16 fitting families gives 32 of 720 arc queries above five points under every fitting tie, against 38 with all eight choices. Even the most favorable ties reach only 36. All 38 possible wins concern one goal, (180, −70) mm. No forward query clears five points with all eight actions.

## Selection and evaluation

For each public query, group the 255 nonempty subsets of corrections by size. At a given size keep every subset covering the most successful states on families 256–271. With the subset fixed, grant the evaluator the correct choice for each state, including those with identical readings. On each exposed block of 16 families, compare its successes against the best constant suffix in that block. Count a query only when the smaller of those two gains strictly exceeds the fee. At five points this requires at least four additional successes out of 64 in **each** block.

| Arc corrections | Queries with tied sets | All ties clear fee | Mean gain clears fee | Any tie clears fee | Hindsight ceiling | Launch conflicts covered / 203 | Floor conflicts covered / 88 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 583 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2 | 668 | 17 | 20 | 22 | 32 | 81–96 | 45–48 |
| 3 | 689 | 32 | 33 | 36 | 38 | 149–173 | 72–75 |
| 4 | 701 | 34 | 35 | 38 | 38 | 172–190 | 82–85 |
| 5 | 719 | 34 | 36 | 38 | 38 | 172–202 | 82–87 |
| 6 | 720 | 34 | 38 | 38 | 38 | 173–203 | 82–88 |
| 7 | 720 | 34 | 38 | 38 | 38 | 182–203 | 83–88 |
| 8 | 0 | 38 | 38 | 38 | 38 | 203 | 88 |

All fee counts use 720 queries. The mean is over the smaller gain of each tied subset. The last two columns sum the query-specific minimum and maximum coverages separately among the same fitting ties. The favorable end of one range need not coincide with a best fee result. Hindsight grants the evaluator access to both blocks when choosing the subset. The archived pair covers 30 launch conflicts, 25 floor conflicts and 13 queries at this price with a perfect selector. Its actual decoder resolves zero of the 203 launch conflicts.

## Interpretation

The loss of six queries for three actions has two components. For four of them the result depends on the fitting tie. For two, no maximizer on the fitting families passes. The large number of ties also includes queries where no action succeeds. This result rules out equivalence under the stated selector. It does not establish a minimum number of actions for a realizable policy or an advantage of paying for access.

Keep [the decoder and control sets frozen](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0028-bound-correction-capacity.md). The [incremental reading check](increment.md) found no five-point wins against all controls. The 60 + 20 archive uses the old motor mapping and lacks a pre-movement packet. Before considering a different policy, require stable outcomes on the 50 + 70 branches, useful distinctions relative to the settled observation, and reproducible gains across goals at fixed movement. Preserve the separate first-choice comparison.

## Reproduction

Run `bash sweep/verify_menu_transfer.sh`. The [tests](../sweep/test_menu_transfer.py) independently enumerate action tuples using sets, exercise a reversal of fitting and evaluation preferences and compare all 11,520 subset-size records with the archived ceilings. [Full price grid](../sweep/menu_transfer/summary.csv) · [Arc](../sweep/menu_transfer/queries_2.csv) · [Forward](../sweep/menu_transfer/queries_6.csv). Raw gains in query files are counts out of 64. The frozen column always uses the same archived pair, irrespective of the enumerated size.
