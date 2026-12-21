# 2. Use different physical systems for distinct controls

Date: 2026-12-21

## Status

Accepted

## Context

A walking policy can learn from ordinary motion, making a deliberately informative movement difficult to identify. A tractable comparator needs simpler mechanics.

## Decision

Run MicroDuck in MuJoCo for locomotion. Use a sliding-object simulator for pushing and a delayed-release analytical example as a positive control for information persistence and cost. Preserve separate metrics and domains.

## Consequences

The comparison can reveal task-specific failures. Pushing is not a MuJoCo MicroDuck result, and a positive analytical example does not validate the biped controller.

**Evidence and related documents**

- [paper/main.tex](../paper/main.tex)
- [research/sequential-pushing/README.md](../research/sequential-pushing/README.md)
- [3132343 · 2026-12-11](https://github.com/CLMNTGQ/probe-or-step/commit/313234340bd9fb1fc5337dcd8e20bce44ec0dc1d)
- [a5d1709 · 2026-12-11](https://github.com/CLMNTGQ/probe-or-step/commit/a5d17098d4336a967d05c1312012f62a8cafa0b3)
- [ba8f1d0 · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/ba8f1d0134bbde6e83dea4c23342d569879581b2)
