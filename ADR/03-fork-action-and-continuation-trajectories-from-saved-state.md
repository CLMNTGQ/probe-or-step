# ADR-03 · Branch from complete state and retain uninterrupted controls

Simulation contract · 21 December 2026

## Context

Counterfactual actions need a common history. Resetting at every gesture would erase the memory and accumulated errors needed to evaluate a continuous mission.

## Decision

Restore physical state, mutable terms, torque and target memory, policy state, delays and random streams before each paired branch. Share the complete prefix up to the intervention. Replay the uninterrupted path through each fork and save success and failure masks. Retain continuous missions separately for persistence and adaptation.

## Consequences and review

Treat branches as repeated outcomes and resample whole starts or missions. Recheck uninterrupted equivalence and phase counters when changing the fork, suffix or restoration scheme.

## Evidence

[Fork controls](../revision/CALIBRATION.md) · [Correction protocol](../revision/correction_design.md) · [Continuous missions](../research/active-route/README.md)
