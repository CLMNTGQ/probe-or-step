# 6. Test predictive memory across multiple decisions

Date: 2026-12-21

## Status

Accepted

## Context

An isolated gesture says little about whether information persists long enough to influence later decisions.

## Decision

Use a recurrent predictor and latest-transition comparator on sequential pushing with withheld dynamics. Retain the delayed-release control, a continuous walking pilot and a hybrid comparison that swaps only the first-choice policy.

## Consequences

The ability to exploit history can coexist with an ordinary first action. The walking ceiling and the first-choice comparison limit a claim about deliberate information gathering.

**Evidence and related documents**

- [research/sequential-pushing/README.md](../research/sequential-pushing/README.md)
- [paper/main.tex](../paper/main.tex)
- [4d1c1b1 · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/4d1c1b1e2930b812d41330e010dbd076bf3198f1)
- [01244fe · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/01244fecc63d2be86a6b07fa069157f4e9a36c09)
- [c02defa · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/c02defaaaa4da5a619f54bec56021bbe594c1458)
- [00aabd8 · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/00aabd8145c5f92937ee1009fec3f53de7f4584d)
