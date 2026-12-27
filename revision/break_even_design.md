# When does the reading change whether an arc pays?

27 December 2026 · Post hoc check before computing the new counts · [Initial menu](menu_design.md)

The fitted selector paid for 68 arcs at five points. We already know that all 68 beat their fitted free alternative with the packet masked in the pooled data. Is there any other query in which the packet changes the sign, and does it happen in both family blocks?

Use the original 720 queries and all four fees in the historical menu. Reconstruct the same held outcomes and cross-fitted choices. At every query, including those where the selector does not choose the arc, compare the arc with its packet, masked and analytically shuffled at identical motion and price. Compute net advantage against the fitted free option and, separately, against the better of the two free mean outcomes on that evaluation subset. This second comparator is privileged. It can never choose an action at deployment. Keep the previously reported goal-and-radius-only selector as a policy comparator.

For each price, control and free comparator count strict gains from nonpositive to positive advantage and losses in the opposite direction. Ties favor a free action. Report all queries and the fitted paid subset, pooled and repeated in both 16-family blocks at the same query. Use the existing full-sample shuffle rate for the pooled score and block-specific rates for the split check. Report target counts. At five points require repeated gains on selected queries for more than one goal, against both packet controls and both free comparisons, before interpreting the sensor as a reason to pay. Count these as descriptive checks on dependent queries. No threshold tuning, neural training, new trajectories or change to A1.
