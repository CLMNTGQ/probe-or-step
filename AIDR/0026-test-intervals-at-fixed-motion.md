# 26. Check the full price range at fixed motion

Date 27 December 2026

## Status

Accepted for development

## Context

The [pointwise result](../revision/break_even.md) left open whether the four prices missed a narrow region where access to the packet would turn the arc into the better option. Motion itself had substantial value.

## Decision

Intersect the profitable full-access region with both control regions where the arc loses or ties. Require the same price and query across the two family blocks. Account separately for the pre-action selector and the privileged free comparator. Retain all empty cases, ties and the original prices. Separate perfect identity at a fixed launch from the actual reading.

## Consequences

[No selected interval](../revision/price_intervals.md) survives in the 0–10 point range. A single wider-range exception does not justify a price change. Keep the menu fixed, retain the uninterrupted option and stop the payment claim on this archive. Before testing any new controller, verify that the feasible corrections agree across step sizes on a numerically qualified simulator. Preserve the A1 draft and the [previous decision](0025-separate-correction-from-first-choice.md).
