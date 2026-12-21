# 8. Track experimental exposure by start and random stream

Date: 2026-12-21

## Status

Accepted

## Context

Repeated rescoring, denser grids and post hoc controls can reuse the same underlying worlds. A different file name gives no guarantee of independence.

## Decision

Maintain explicit consumed and reserved reset ranges and separate streams for simulation, noise, training and uncertainty. Keep boundary replays in the original cohort. Reconcile other execution histories before allocating additional starts.

## Consequences

The final walking calibration uses the recorded 32 fitting and 32 validation resets. Grid refinements share starts. This ledger alone cannot certify unlisted seeds as untouched.

**Evidence and related documents**

- [revision/SEEDS.md](../revision/SEEDS.md)
- [revision/CALIBRATION.md](../revision/CALIBRATION.md)
- [bb1d084 · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/bb1d08434bcbc8b0894c10b80a1fe6c545e0dcfc)
- [2ffbac9 · 2026-12-16](https://github.com/CLMNTGQ/probe-or-step/commit/2ffbac9c3f9a4e075eab2ed2e081fd676f23a8d5)
- [4a4796e · 2026-12-16](https://github.com/CLMNTGQ/probe-or-step/commit/4a4796e710e795c8fb3599c0a7a5bb3cfc6e6acb)
