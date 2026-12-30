# ADR-0008 · Track exposure by start, ancestry and random stream

Evidence policy · First recorded 21 December 2026 · Reviewed 30 December 2026

## Context

Rescoring the same underlying worlds on a denser grid can look like new evidence. Distinct filenames or row numbers cannot demonstrate independence.

## Decision

Maintain explicit consumed and reserved reset ranges and separate streams for simulation, noise, learning and uncertainty. Keep boundary replays in the original cohort. Reconcile all known execution histories before allocating additional starts.

## Consequences and review

Mark unresolved ancestry as uncertain. Reuse remains development work. Verify lineage before proposing calibration or confirmation and review the ledger after any change of reset generator.

## Evidence

[Seed register](../revision/SEEDS.md) · [Calibration record](../revision/CALIBRATION.md)

Original records · [ADR-0008](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/ADR/0008-track-experimental-exposure-by-start-and-random-stream.md)
