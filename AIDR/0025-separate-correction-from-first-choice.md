# 25. Separate the value of correction from the first movement

Date 26 December 2026

## Status

Accepted for development

## Context

A packet may predict a shared translation and improve a binary correction even while action differences become harder to predict. The strongest free command was missing from the historical selector.

## Decision

Retain the original two-prefix comparison. Fit a separate fixed ridge on samples through 1,200 ms, compare with translation and response controls and check all 28 pairwise gaps. In a post hoc comparison add the fitted continuous command to the first choice. Estimate utilities by leaving one fitting family out, then evaluate on 32 disjoint exposed families. Mask arc access with both fixed and reselected first choices. Keep all goals and fees.

### Model review · 27 December 2026

The historical controller uses two distinct rules.

1. **Before moving**, average the held-family gross success of each option over 16 fitting folds. For each query, choose the uninterrupted command, corrected forward motion or corrected paid arc by predicted net success. Ties favor the earlier option in that order. Refit the underlying rules on all 16 fitting families for evaluation. No evaluation packet enters the first choice.
2. **At tick 60**, the [ridge reader](../sweep/switch.py) processes three 20-channel samples, standardized on fitting data, with penalty 0.05. It predicts eight XY endpoints. The policy switches from its fitted primary correction to its fitted fallback only when the primary is predicted to miss and the fallback to succeed. Without a packet it retains the primary. The paid arc incurs the fee once even if its reading is hidden.

The [interval evaluator](0026-test-intervals-at-fixed-motion.md) keeps the fitted scores fixed and applies the selection rule at each price. The [tick-50 interface](../ADR/0016-isolate-the-packet-at-the-correction-boundary.md) has a different menu and observation shape.

## Consequences

The arc's response error worsens. Stop that mechanism claim. With the larger menu the rule gains 2.055 points against the fitted free option at five points. Arc access adds 0.067 [0.018, 0.117] at fixed initial choices, and every selected arc remains beneficial without its reading. Treat this as a small development signal concentrated on one target. Retain the simple controls and require independent evidence before model transfer. A1 is unchanged.

[Earlier decision](0024-measure-what-a-correction-message-can-change.md) · [Ridge protocol](../revision/switch_design.md) · [Menu protocol](../revision/menu_design.md) · [Results and controls](../revision/switch.md) · [Implementation](../sweep/menu.py)
