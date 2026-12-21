# 15. Separate consequence prediction from corrective feedback

Date: 2026-12-21

## Status

Accepted

## Context

A planner may lose because it predicts the wrong suffix, updates its state incorrectly or chooses a poor first movement.

## Decision

Measure the loss of recoverability under dynamics shift, then hold the first command fixed and test one update after the observation. Compare with a fixed sequence and a physics grid, disclosing privileged parameters.

## Consequences

The shifted walking comparison failed. A single feedback correction sometimes spoiled achievable successes. Keep those outcomes separate from later movement-selection scores.

**Evidence and related documents**

- [revision/CONSEQUENCES.md](../revision/CONSEQUENCES.md)
- [revision/FEEDBACK.md](../revision/FEEDBACK.md)
- [e3dbbc9 · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/e3dbbc9a66e501a10bbd6a7426c6f28bcfce9134)
- [febb36b · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/febb36b6268e3b9f53faf55ef1189b9e7057696b)
