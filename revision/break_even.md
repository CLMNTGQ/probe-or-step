# Does a reading make the arc worth paying for?

27 December 2026 · [Development protocol](break_even_design.md) · [All counts](../sweep/break_even/counts.csv) · [Cases with a change](../sweep/break_even/changes.csv) · [Code](../sweep/break_even.py)

**At five points, reading the packet changes the sign of the mean advantage in zero of 720 queries.** This includes the 68 queries on which the rule selected an arc. The finding holds against a masked packet and shuffled corrections, using either the fitted free option or the better of the two free mean outcomes on this archive. The latter is a privileged diagnostic.

The [historical motor error](../sweep/MOTOR-AUDIT.md) affects the bank. This post hoc diagnostic uses the same 32 exposed families as the [three-option study](switch.md). No untouched evaluation, new training or simulator transfer took place.

## Value of a correction versus value of paying

The [earlier comparison](../sweep/switch/menu_contrasts.csv) found +2.055 points for the three-option rule over its fitted free alternative. At fixed first choices, the packet adds 0.067 points on average across the grid. It helps in 25 queries and hurts in 11. The rule scores 60.971 points against 60.822 for an initial choice based on goal and radius alone. A correction can improve the success rate of an already profitable arc.

For each query, subtract the same free option and fee from the full and control arc scores. A gain crosses from a nonpositive advantage with the control to a positive one with the reading. A loss crosses in the other direction. Count the sign of the **mean** across families, launches and paired floor slots. Individual successes and failures can change within a query.

| Price (points) | Gains / losses, pooled | Families 320–335 | Families 336–351 | Same gains / losses in both blocks |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| 1 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| 5 | 0 / 0 | 2 / 0 | 0 / 1 | 0 / 0 |
| 10 | 1 / 0 | 0 / 0 | 1 / 2 | 0 / 0 |

All 720 queries, fitted free comparator, arc packet masked. The [full table](../sweep/break_even/counts.csv) includes selected-only counts and an analytical shuffle that uses the observed switching rate of the relevant subset. At five points the shuffle gives one gain in the first block and one loss in the second, on different queries.

**The ten-point exception.** With 15 g, tile 4, target (180, −70) mm and a 10 mm radius, the pooled advantage moves from −0.625 to +0.156 points. The fitted selector did not choose that arc. In the first block both variants lose. In the second both win. No single query shows a repeated sign change in both blocks at any of the four prices. The observed queries share trajectories. These counts do not estimate a population frequency.

**Decision.** Keep the free uninterrupted command available. The tested packet helps some corrections, but the evidence does not justify paying for information. Freeze this menu. On a qualified simulator, compare reading and masking at the same state and physical cost, before enlarging the policy or introducing a learned forecast. A1 and prior outcomes stand.

## Reproduce

Run `bash sweep/verify_switch.sh` from the repository root. The [tests](../sweep/test_break_even.py) check tie handling, the privileged comparator, selected and rejected queries, the previous menu and the counts reconstructed from every changed case. The runner refits the existing menu and reproduces both new tables using the existing bank.
