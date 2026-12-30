# ADR-0003 · Pin the robot and walking controller as a single reference

Robot reference · First recorded 21 December 2026 · Reviewed 30 December 2026

## Context

The gait checkpoint, actuator dynamics and command delay can change both what a movement reveals and what remains correctable.

## Decision

Use the pinned ground-contact MicroDuck, velstand policy and BAM M6 stack for the historical walking comparison. Freeze model assets, mappings, clock rates and delay streams together for each bank. Keep later simulator variants distinguishable from the archived controller.

## Consequences and review

A stack change requires matched replay before sharing outcomes. The historical controller cannot establish onboard latency or hardware behavior. Keep the original motor mapping identifiable in all rescoring.

## Evidence

[Robot setup](../research/microduck-sim/README.md) · [Historical motor audit](../sweep/MOTOR-AUDIT.md) · [Replay](../sweep/README.md)

Original records · [ADR-0003](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/ADR/0003-pin-the-microduck-control-stack.md)
