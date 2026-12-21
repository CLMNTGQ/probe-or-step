# 9. Retain per-start evidence and a second scorer

Date: 2026-12-21

## Status

Accepted

## Context

A summary success rate cannot reveal whether the reading or the movement changed a decision. A scoring bug can also mimic a physical impossibility.

## Decision

Archive histories, response probabilities, success masks, unrounded errors and per-start actions. Verify the base and midpoint grids, shared prefixes and duplicated worlds with a second implementation. Provide both archive replay and full recollection.

## Consequences

The compact archives support independent arithmetic checks using the same data. The direct branch contains five padding samples that must be removed for time-series analysis. A same-operator replay still needs an independent replication.

**Evidence and related documents**

- [revision/calibration_verify.sh](../revision/calibration_verify.sh)
- [revision/calibration_check.py](../revision/calibration_check.py)
- [revision/CALIBRATION.md](../revision/CALIBRATION.md)
- [3eb4fa5 · 2026-12-16](https://github.com/CLMNTGQ/probe-or-step/commit/3eb4fa587eea4bfc13931a6c76765884f1761a73)
- [8d49746 · 2026-12-16](https://github.com/CLMNTGQ/probe-or-step/commit/8d497461e59c6167c7c273ed87af83eb4e9752ec)
- [4a4796e · 2026-12-16](https://github.com/CLMNTGQ/probe-or-step/commit/4a4796e710e795c8fb3599c0a7a5bb3cfc6e6acb)
