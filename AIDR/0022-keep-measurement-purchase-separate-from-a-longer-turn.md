# 22. Keep measurement purchase separate from a longer turn

Date: 2026-12-21

## Status

Accepted

Follows [AIDR-0021](0021-study-the-time-remaining-for-correction.md).

## Context

Under the original correction duration neither signed pulse offers disjoint corrections for the two gains. Extending the second command by one pulse creates two such starts out of 32. The paired planner values a reading on both, although it can already choose the movement without a reading on one coarse-grid start. The public controller gains nothing from access at the longer duration.

## Decision

Keep the original duration as a control, retain waiting as an explicit free alternative, and hold the movement selector at development. Preserve the fixed-motion reading purchase in A1 as the draft primary. Use the paired solution as a diagnostic only. Do not select another duration from these validation outcomes.

## Consequences

The literal zero-opportunity rule does not close the movement question. The rare conditional switches do not justify promoting the longer turn or training a new selector. The history policy loses 8.75 and 11.88 net points across the two grids with waiting available. The next comparison for review isolates the reading at fixed motion and cost. No new test population is assigned.

**Evidence and related documents**

- [Design](../revision/correction_design.md) and [report](../revision/correction_window.md)
- [Eight uninterrupted case replays](../revision/correction_cases.csv)
- [A1](../revision/A1.md) and [original failed screen](0020-retain-the-failed-command-calibration-screen.md)
