# ADR-0005 · Keep gait feedback independent of planner access

Information boundary · First recorded 21 December 2026 · Reviewed 30 December 2026

## Context

Disabling low-level feedback changes the movement as well as the evidence available to the decision maker. A comparison under that intervention would confound sensing and control.

## Decision

Keep gait feedback active in every arm. Change only what the planner may anticipate or observe. Separate the public initial context, movement, observation and correction in the interface. Preserve the information obtained through ordinary direct movement.

## Consequences and review

A packet contrast must use identical movement up to the correction. Review the boundary if a new controller has shared memory between the gait loop and planner or if masking changes the trajectory.

## Evidence

[Permission test](../revision/FORK.md) · [Availability study](../research/availability-gate/README.md) · [Packet boundary](0016-isolate-the-packet-at-the-correction-boundary.md)

Original records · [ADR-0005](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/ADR/0005-keep-gait-feedback-separate-from-planner-information.md)
