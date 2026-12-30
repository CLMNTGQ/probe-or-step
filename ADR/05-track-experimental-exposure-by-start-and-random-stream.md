# ADR-05 · Track exposure by start, ancestry and random stream

Evidence policy · 21 December 2026

## Context

Rescoring the same underlying worlds on a denser grid can look like new evidence. Distinct filenames or row numbers cannot demonstrate independence.

## Decision

Maintain explicit consumed and reserved reset ranges and separate streams for simulation, noise, learning and uncertainty. Keep boundary replays in the original cohort. Reconcile all known execution histories before allocating additional starts.

## Consequences and review

Mark unresolved ancestry as uncertain. Reuse remains development work. Verify lineage before proposing calibration or confirmation and review the ledger after any change of reset generator.

## Evidence

[Seed register](../revision/SEEDS.md) · [Calibration record](../revision/CALIBRATION.md)
