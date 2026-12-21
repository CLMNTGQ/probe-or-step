# 7. Test adaptive forgetting under hidden changes

Date: 2026-12-21

## Status

Accepted

## Context

An old observation may mislead after the object or contact regime changes. Recent-only memory can masquerade as learned change detection.

## Decision

Compare learned updates with fixed smoothing and last-contact controls. Vary hidden replacements and predictive targets. Audit the weight on the newest packet in stable as well as changing regimes.

## Consequences

Pushing benefits from adaptation in the recorded setting. In walking the gate saturates even on stable contacts. The experiment cannot establish selective forgetting by that gate.

**Evidence and related documents**

- [research/two-timescale/README.md](../research/two-timescale/README.md)
- [revision/AUDIT.md](../revision/AUDIT.md)
- [4187d56 · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/4187d56cd2caba3bc6b5bbc071510ed6c241ad4d)
- [07751bd · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/07751bd04c4404a176266173a9559307604739dd)
- [bb1d084 · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/bb1d08434bcbc8b0894c10b80a1fe6c545e0dcfc)
