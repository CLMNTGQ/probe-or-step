# 3. Pin the MicroDuck control stack

Date: 2026-12-21

## Status

Accepted

## Context

A change in motor response, walking policy or command delay would change both the information in a gesture and its mechanical cost.

## Decision

Use the Pollen ground-contact model, the pinned velstand v10 ONNX checkpoint and BAM M6. Run physics at 200 Hz, control at 50 Hz and seed the 3–6 substep delay. The walking policy drives 14 joints with the mouth held fixed.

## Consequences

Pinning makes paired rollouts comparable. Onboard filtering, communications and real hardware latency remain outside the experiment. Other projects may share these pins while defining different tasks.

**Evidence and related documents**

- [research/microduck-sim/README.md](../research/microduck-sim/README.md)
- [paper/main.tex](../paper/main.tex)
- [30fc84e · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/30fc84eca3a39ec48fb4bf0fb73cf411869cd30a)
