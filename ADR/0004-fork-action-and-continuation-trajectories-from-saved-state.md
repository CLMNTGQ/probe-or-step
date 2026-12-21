# 4. Fork action and continuation trajectories from saved state

Date: 2026-12-21

## Status

Accepted

## Context

A pivot and a direct step cannot be compared fairly if reset variation or control memory changes between them.

## Decision

Settle on the common floor and restore MuJoCo, torque, targets, delay queue, random generator, policy memory, damping and friction before each branch. Restore again before each suffix in the original paired design.

## Consequences

Alternative actions share one initial state. They remain correlated outcomes. Resample whole starts and preserve an uninterrupted replay check rather than treating branches as independent trials.

**Evidence and related documents**

- [research/microduck-sim/README.md](../research/microduck-sim/README.md)
- [revision/CALIBRATION.md](../revision/CALIBRATION.md)
- [30fc84e · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/30fc84eca3a39ec48fb4bf0fb73cf411869cd30a)
- [3eb4fa5 · 2026-12-16](https://github.com/CLMNTGQ/probe-or-step/commit/3eb4fa587eea4bfc13931a6c76765884f1761a73)
