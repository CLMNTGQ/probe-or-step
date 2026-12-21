# 5. Vary goal geometry and prior information before attributing a probe

Date: 2026-12-21

## Status

Accepted

## Context

A pivot can be mechanically compatible with a target even if the feedback has little value. A weak direct action can make lateral weight shift or body roll look informative.

## Decision

Vary pose tolerance, prior reliability, gesture family and feedback announcement under matched continuation choices. Compare against a duration-selected adaptive walk and check whether continuation optima actually differ between supports.

## Consequences

A change in first motion is ambiguous without an information control. Reusing the same starts across goals creates correlated scores. Keep the unsuccessful trace-availability comparison.

**Evidence and related documents**

- [paper/main.tex](../paper/main.tex)
- [research/availability-gate/README.md](../research/availability-gate/README.md)
- [343c12b · 2026-12-11](https://github.com/CLMNTGQ/probe-or-step/commit/343c12be0d0efa91d4fff326f3da0028ae979915)
- [0453df3 · 2026-12-11](https://github.com/CLMNTGQ/probe-or-step/commit/0453df312d05d2b9e3355faf434ca867a4a26562)
