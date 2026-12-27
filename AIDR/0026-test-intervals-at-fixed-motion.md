# 26. Check the full price range at fixed motion

Date 27 December 2026

## Status

Accepted for development

## Context

The [pointwise result](../revision/break_even.md) left open whether the four prices missed a narrow region where access to the packet would turn the arc into the better option. Motion itself had substantial value.

## Decision

Intersect the profitable full-access region with both control regions where the arc loses or ties. Require the same price and query across the two family blocks. Account separately for the pre-action selector and the privileged free comparator. Retain all empty cases, ties and the original prices. Separate perfect identity at a fixed launch from the actual reading.

### Keep the price analysis outside the policy

For the same motion and free comparator, let F, M and S be the gross advantages in percentage points with full access, masked access and analytically shuffled switches. A fee c is decisive when `max(0, M, S) ≤ c < F`. Intersect these intervals across both blocks and both free comparisons. For a selected purchase also require c strictly below the fitted pre-action cutoff. The evaluator alone sees the better free mean on each evaluation subset. Neither those means nor the interval endpoints enter the selector.

This diagnostic charges for the arc. The [A1 draft](../revision/A1.md) separately asks about buying access on an identical trajectory under a varying prior. Its candidate primary and costs remain unchanged.

## Consequences

[No selected interval](../revision/price_intervals.md) survives in the 0–10 point range. A single wider-range exception does not justify a price change. Keep the menu fixed, retain the uninterrupted option and stop the payment claim on this archive. Before testing any new controller, verify that the feasible corrections agree across step sizes on a numerically qualified simulator. Preserve the A1 draft and the [previous decision](0025-separate-correction-from-first-choice.md).

Pooling yields two opportunities, both declined. Requiring a common price in both blocks gives zero of 720 queries even before selection. These queries reuse the same 32 exposed families under the historical motor mapping. The count describes this grid and these rules. It cannot establish that sensing is always worthless.

**Evidence and related documents**

- [Evaluator](../sweep/price_intervals.py) · [Exact comparison tests](../sweep/test_price_intervals.py) · [Summary](../sweep/price_intervals/summary.csv)
- [Historical policy](../sweep/menu.py) · [Separate correction interface](../ADR/0016-isolate-the-packet-at-the-correction-boundary.md)
