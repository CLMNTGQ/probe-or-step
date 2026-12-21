# 21. Study the time remaining for correction

Date: 2026-12-21

## Status

Accepted

## Context

At the original deadlines even perfect knowledge often cannot supply a different successful continuation for both gain states.

## Decision

Compare the original deadline and one mechanically justified correction window while keeping observation quality and goals fixed. Inspect feasible sets before fitting. Separate a direct adaptive action, a matched wait, fixed probes and selective acquisition.

## Consequences

The 100 ms extension yields disjoint corrections for two starts. The public policy chooses no paid action at this duration. [AIDR-0022](0022-keep-measurement-purchase-separate-from-a-longer-turn.md) retains the original control and A1. No confirmatory seeds were used.

**Evidence and related documents**

- [Development 1B](../revision/correction_window.md)
- [nextstep.md](../nextstep.md)
- [revision/CALIBRATION.md](../revision/CALIBRATION.md)
- [4a4796e · 2026-12-16](https://github.com/CLMNTGQ/probe-or-step/commit/4a4796e710e795c8fb3599c0a7a5bb3cfc6e6acb)
