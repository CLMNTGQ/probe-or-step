# 10. Keep the physical pilot separate from simulation

Date: 2026-12-21

## Status

Accepted

## Context

A simulated pair can be restored exactly. Two robot executions differ in pose, timing and contact. A fixed-continuation pilot cannot measure adaptive control success.

## Decision

Keep the proposed physical pilot distinct from all simulator experiments. Document randomized blocks and independent motion scoring, with session-level uncertainty. Hold hardware claims until actual measurements exist.

## Consequences

The 60 fixed-continuation trials in the manuscript are a design allocation only. Future hardware work needs a separate execution decision and a record of actual trials.

**Evidence and related documents**

- [paper/main.tex](../paper/main.tex)
- [revision/AUDIT.md](../revision/AUDIT.md)
- [30fc84e · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/30fc84eca3a39ec48fb4bf0fb73cf411869cd30a)
- [bb1d084 · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/bb1d08434bcbc8b0894c10b80a1fe6c545e0dcfc)
