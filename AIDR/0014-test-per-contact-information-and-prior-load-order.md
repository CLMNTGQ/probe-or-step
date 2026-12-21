# 14. Test per-contact information and prior load order

Date: 2026-12-21

## Status

Accepted

## Context

A sequence effect can arise from the order of previous loads rather than the information available at the last contact.

## Decision

Compare contact prefixes with matched filters and shuffled observations. Separately test synthetic load-order memory on paired resets and check remaining improvement using fixed downstream decisions.

## Consequences

Order changed outcomes, but the history-aware planner left little advantage over the calibrated filter. These studies did not justify the planned next neural stage.

**Evidence and related documents**

- [revision/PREFIX.md](../revision/PREFIX.md)
- [revision/MEMORY.md](../revision/MEMORY.md)
- [ae2f6d6 · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/ae2f6d6cc198b17492f77cf5393d7bb77ad19d06)
- [00dfcd7 · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/00dfcd74725d8b148231e10b899116303ccfbb38)
