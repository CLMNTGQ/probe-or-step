# ADR-0004 · Branch from complete state and retain uninterrupted controls

Simulation contract · First recorded 21 December 2026 · Reviewed 30 December 2026

## Context

Counterfactual actions need a common history. Resetting at every gesture would erase the memory and accumulated errors needed to evaluate a continuous mission.

## Decision

Restore physical state, mutable terms, torque and target memory, policy state, delays and random streams before each paired branch. Share the complete prefix up to the intervention. Replay the uninterrupted path through each fork and save success and failure masks. Retain continuous missions separately for persistence and adaptation.

## Consequences and review

Treat branches as repeated outcomes and resample whole starts or missions. Recheck uninterrupted equivalence and phase counters when changing the fork, suffix or restoration scheme.

## Evidence

[Fork controls](../revision/CALIBRATION.md) · [Correction protocol](../revision/correction_design.md) · [Continuous missions](../research/active-route/README.md)

Original records · [ADR-0004](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/ADR/0004-fork-action-and-continuation-trajectories-from-saved-state.md) · [ADR-0006](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/ADR/0006-preserve-uninterrupted-missions-alongside-restored-branches.md) · [ADR-0014](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/ADR/0014-reuse-physical-prefixes-and-archive-correction-outcomes.md)
