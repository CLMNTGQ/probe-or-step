# 28. Check available corrections before attributing failure to sensors

28 December 2026 · Accepted for development evaluation

## Context

The [paired launch audit](../revision/launch.md) found different readings in all 203 conflicting starts for the historical arc. The saved rule solved none of those pairs. A bit can choose only among the corrections that are available.

## Decision

Keep the saved actions and decoder frozen. Compare their coverage to an oracle for each possible action count. Require the same subset per public query across blocks, with no identity labels or hindsight choices returned to the policy. Keep coverage and fixed-motion value separate. Before changing the decoder, test the information left after the observations available before movement. Require net gain against the original controls at the same fee.

## Consequences

The [complete diagnostic](../revision/menu-capacity.md) shows that the saved choice of actions and the two-action restriction both lose coverage. These are optimistic bounds over exposed historical states. No new correction architecture, training or policy evaluation on the proposed simulator is authorized.

## 28 December 2026 · Selection check

The [transfer audit](../revision/menu-transfer.md) excludes evaluation outcomes from selecting action subsets. Preserve all ties or use an independently specified tie rule. Three actions match the full hindsight query count only with access to evaluation outcomes under the tested selection rule. This provides no basis to expand the deployed choices.
