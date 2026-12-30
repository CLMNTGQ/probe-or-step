# ADR-0002 · Keep evidence from distinct physical domains separate

Study scope · First recorded 21 December 2026 · Reviewed 30 December 2026

## Context

Locomotion, pushing, delayed-release examples and hardware expose different mechanisms. Simulated state restoration has no exact counterpart in repeated physical trials.

## Decision

Use MuJoCo MicroDuck for gait, sliding-object dynamics for pushing and an analytical example for persistence and cost. Report each domain separately. A physical pilot needs its own randomized blocks, independent motion scoring and session-level uncertainty.

## Consequences and review

A successful control cannot validate a different domain. The proposed hardware allocation supplies no measured trials. Review transfer only with a corresponding protocol and evidence from the receiving domain.

## Evidence

[Pushing](../research/sequential-pushing/README.md) · [Walking](../research/microduck-sim/README.md) · [Evidence audit](../revision/AUDIT.md)

Original records · [ADR-0002](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/ADR/0002-use-different-physical-systems-for-distinct-controls.md) · [ADR-0010](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/ADR/0010-keep-the-physical-pilot-separate-from-simulation.md)
