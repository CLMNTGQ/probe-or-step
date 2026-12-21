# 20. Retain the failed command-calibration screen

Date: 2026-12-21

## Status

Accepted

## Context

A hidden gain change after two ordinary commands should make a fresh packet potentially useful. The comparison can fail if there is no state-specific corrective action left.

## Decision

Pair two gain states, positive and negative probes, and nested base and midpoint grids. Keep the original fixed-plan state comparison. Report state-conditioned post hoc alternatives separately. Audit packet use and the physical choice under equal costs.

## Consequences

Both grids yielded 0/32 walking switches. Pushing yielded 88/256 and 91/256 and still missed the full screen. Hold transfer training and a confirmatory claim. Check remaining correction time before reopening the movement study.

**Evidence and related documents**

- [revision/CALIBRATION.md](../revision/CALIBRATION.md)
- [revision/calibration_check.py](../revision/calibration_check.py)
- [revision/JOURNAL.md](../revision/JOURNAL.md)
- [2ffbac9 · 2026-12-16](https://github.com/CLMNTGQ/probe-or-step/commit/2ffbac9c3f9a4e075eab2ed2e081fd676f23a8d5)
- [3eb4fa5 · 2026-12-16](https://github.com/CLMNTGQ/probe-or-step/commit/3eb4fa587eea4bfc13931a6c76765884f1761a73)
- [8d49746 · 2026-12-16](https://github.com/CLMNTGQ/probe-or-step/commit/8d497461e59c6167c7c273ed87af83eb4e9752ec)
- [4a4796e · 2026-12-16](https://github.com/CLMNTGQ/probe-or-step/commit/4a4796e710e795c8fb3599c0a7a5bb3cfc6e6acb)
