# ADR-02 · Pin the robot and walking controller as a single reference

Robot reference · 21 December 2026

## Context

The gait checkpoint, actuator dynamics and command delay can change both what a movement reveals and what remains correctable.

## Decision

Use the pinned ground-contact MicroDuck, velstand policy and BAM M6 stack for the historical walking comparison. Freeze model assets, mappings, clock rates and delay streams together for each bank. Keep later simulator variants distinguishable from the archived controller.

## Consequences and review

A stack change requires matched replay before sharing outcomes. The historical controller cannot establish onboard latency or hardware behavior. Keep the original motor mapping identifiable in all rescoring.

## Evidence

[Robot setup](../research/microduck-sim/README.md) · [Historical motor audit](../sweep/MOTOR-AUDIT.md) · [Replay](../sweep/README.md)
