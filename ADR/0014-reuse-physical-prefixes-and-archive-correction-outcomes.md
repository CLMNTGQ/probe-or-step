# 14. Reuse physical prefixes and archive correction outcomes

Date: 2026-12-21

## Status

Accepted

## Context

A duration comparison can change the trajectory before the intervention if the policy memory, actuator state or delay queue differs across branches. Repeating a reset in independent runs also makes pairing hard to audit.

## Decision

Restore the complete simulator and controller state at the approach, movement and first-command forks. Branch again at the end of the second command, either holding or repeating the same command for five ticks before holding. Compare uninterrupted replays on the four split boundaries. Retain the ordered errors and phase counters for both windows in small binary parts. Save explicit success and failure masks for each start. The public policy reads historical measurements only.

## Consequences

All comparisons share the same prefix and fitting split. Deadline, grid and gain variants are dependent outcomes. The compact archive supports rescoring and retains terminal pose hashes. Reconstructing the raw motion requires the policy and simulator. The original controller implementation remains unchanged.

**Evidence and related documents**

- [Design](../revision/correction_design.md)
- [Simulator](../revision/correction_walk.py) and [evaluation](../revision/correction_score.py)
- [Development report](../revision/correction_window.md)
