# 6. Preserve uninterrupted missions alongside restored branches

Date: 2026-12-21

## Status

Accepted

## Context

Resetting after each gesture loses persistence, switches and accumulated errors. Those mechanisms matter when history may become stale.

## Decision

Use continuous walking and sequential pushing experiments for history and adaptation. Retain restored forks for controlled counterfactuals. Track block and mission identity when rescoring actions.

## Consequences

A 35.2 s mission can test closed-loop operation. Its blocks are repeated measurements. Mission duration alone cannot establish that information stays useful for that long.

**Evidence and related documents**

- [research/sequential-pushing/README.md](../research/sequential-pushing/README.md)
- [research/two-timescale/README.md](../research/two-timescale/README.md)
- [research/active-route/README.md](../research/active-route/README.md)
- [00aabd8 · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/00aabd8145c5f92937ee1009fec3f53de7f4584d)
- [07751bd · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/07751bd04c4404a176266173a9559307604739dd)
- [e9e280e · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/e9e280e626d1055911f9df4e011b010d503d5f8c)
