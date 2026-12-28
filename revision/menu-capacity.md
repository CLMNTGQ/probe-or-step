# How much does a two-action correction menu leave unresolved?

28 December 2026 · [Protocol](menu-capacity-design.md) · [Frozen choices](launch.md) · [Code](../sweep/menu_capacity.py)

**The saved actions and the number of choices both matter.** After the historical arc, 203 pairs of starts on the same floor require different corrections. Even with perfect information the saved two actions cover only 30 pairs. The best two actions chosen in hindsight for each public query cover 124. Three cover 184. The actual historical decoder resolved zero of these pairs.

## What this ceiling grants

For every public query, enumerate all 255 nonempty subsets of eight suffixes. A given subset must be shared across both blocks, launches and floors. Within that subset an oracle knows the successful actions for every hidden state. It may distinguish identical readings. Coverage requires that both members of a conflict have a successful action available. Separately, count how many queries would gain strictly more than five points over each block's own best constant suffix at fixed motion. Optimize each column independently. No policy is learned or selected.

| Allowed actions after the arc | Launch conflicts covered / 203 | Floor conflicts covered / 88 | Queries above five points in both blocks / 720 |
| --- | ---: | ---: | ---: |
| Historical pair with perfect choice | 30 | 25 | 13 |
| Best single action | 0 | 0 | 0 |
| Best two | 124 | 60 | 32 |
| Best three | 184 | 79 | 38 |
| Best four | 201 | 86 | 38 |
| Best five through eight | 203 | 88 | 38 |

At least five actions are needed to cover every conflict in the most demanding queries on either axis. Of the 48 queries with same-floor launch conflicts, 18 are fully covered with two choices, 35 with three, 46 with four and all 48 with five. All launch conflicts concern a single goal. For the forward prefix the best two actions cover 25 of 26 launch conflicts and the single floor conflict. Even eight actions cannot clear the five-point comparison for any forward query in both blocks.

The gap between 30 and 124 comes from the particular saved choices. The remaining 79 launch conflicts exceed the capacity of any common two-action subset per query on this archive. The five-point count saturates earlier than full conflict coverage because it measures mean success. There is no implication that a three-way controller will achieve that score. The oracle sees outcomes, reuses exposed families and assumes perfect observations. These ceilings have a different comparator from the movement-price test and cannot be subtracted from its 70 wins.

## Decision

Keep the historical binary rule frozen. On a qualified bank, first check whether permitted readings add information beyond an observation before movement. Then measure whether a fixed set of available suffixes can use that information at a gain across goals. Reconsider the correction architecture only with both conditions met. The historical motor limitation and the 60 + 20 branch remain in force. No extrapolation to the 50 + 70 branch or payment claim.

[Summary](../sweep/menu_capacity/summary.csv) · [All queries](../sweep/menu_capacity/queries.csv) · [Independent check](../sweep/test_menu_capacity.py)

Run `bash sweep/verify_menu_capacity.sh` from the repository root. The independent scorer reconstructs successful states directly from XY coordinates and alignment. It verifies all 1,440 query records with explicit set unions. Columns named gain report additional successful states in the weaker block relative to the block-specific constant, out of 64. Each conflict axis counts pairs across 64 comparisons per query.
