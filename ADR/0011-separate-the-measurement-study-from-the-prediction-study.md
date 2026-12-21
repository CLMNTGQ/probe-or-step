# 11. Separate the measurement study from the prediction study

Date: 2026-12-21

## Status

Accepted

## Context

Physical-JEPA withholds the queried pair. Probe-or-Step deliberately asks whether observing a first movement improves the next choice.

## Decision

Keep this repository responsible for sensor permissions, opportunity cost, continuations and net utility. Link the companion study for prior prediction and the common MicroDuck conventions. Preserve the baseline controllers and the distinct pushing task.

## Consequences

The current controller does not import a Physical-JEPA checkpoint. Performance and seeds remain study-specific. A future interface needs tests before it can support a transfer claim.

**Evidence and related documents**

- [revision/FORK.md](../revision/FORK.md)
- [revision/CALIBRATION.md](../revision/CALIBRATION.md)
- [e4e3565 · 2026-12-13](https://github.com/CLMNTGQ/probe-or-step/commit/e4e3565f5c1bf00171681fa7ab2e402791969276)
- [4a4796e · 2026-12-16](https://github.com/CLMNTGQ/probe-or-step/commit/4a4796e710e795c8fb3599c0a7a5bb3cfc6e6acb)
