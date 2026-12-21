# 5. Keep gait feedback separate from planner information

Date: 2026-12-21

## Status

Accepted

## Context

Masking the low-level stabilizing loop would change both the movement and the available evidence. A reported information effect would then include a controller intervention.

## Decision

Leave the gait controller active. Change only what the high-level planner can see or anticipate. Record before-action information, the first command, the observation and the resulting suffix as separate stages.

## Consequences

A masked packet can be compared on the same physical movement. Ordinary direct motion may remain informative. A benefit on that branch is a real competing explanation.

**Evidence and related documents**

- [research/availability-gate/README.md](../research/availability-gate/README.md)
- [revision/FORK.md](../revision/FORK.md)
- [8455d82 · 2026-12-13](https://github.com/CLMNTGQ/probe-or-step/commit/8455d82668083c8ea3221dacf3843e054d7fefa9)
- [e4e3565 · 2026-12-13](https://github.com/CLMNTGQ/probe-or-step/commit/e4e3565f5c1bf00171681fa7ab2e402791969276)
