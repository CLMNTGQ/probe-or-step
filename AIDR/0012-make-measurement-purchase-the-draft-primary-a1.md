# 12. Make measurement purchase the draft primary A1

Date: 2026-12-21

## Status

Accepted

Supersedes [AIDR-0011](0011-screen-a-movement-first-primary-with-a-secondary-model-comparison.md)

## Context

Changing the first motion entangles mechanics with information. A price-sensitive control can already decline an expensive reading without reasoning about the prior.

## Decision

At a fixed physical fork compare a prior-dependent Bayesian purchase threshold with a price-only threshold calibrated on separate data. Hold trajectory and reader fixed. Charge access once. Integrate price over the stated range and score success minus price. Keep B secondary.

## Consequences

The observed development gain is close to an ideal binary example. This narrows the claim. A1 is the selected draft question, with confirmation and any replacement still open for review.

**Evidence and related documents**

- [revision/A1.md](../revision/A1.md)
- [revision/PLAN_4.md](../revision/PLAN_4.md)
- [revision/CALIBRATION.md](../revision/CALIBRATION.md)
- [785f862 · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/785f862ca57a75085becbded735274c54e0055b2)
- [4a4796e · 2026-12-16](https://github.com/CLMNTGQ/probe-or-step/commit/4a4796e710e795c8fb3599c0a7a5bb3cfc6e6acb)
