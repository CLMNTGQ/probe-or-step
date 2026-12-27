# Architecture Decision Records · probe-or-step

[Plan](../nextstep.md) · [Other register](../AIDR/README.md) · [Companion ADR](https://github.com/CLMNTGQ/Physical-JEPA/tree/main/ADR) · [Paper](../paper/main.pdf)

This register covers system boundaries, simulation, storage and reproducibility. The date is when the record was written. Linked commits establish the original sequence. Older choices are reconstructed from the cited files and grouped by decision. Accepted means that the choice was used in its stated study. It does not imply a positive result, a frozen confirmatory protocol or release approval. A proposed entry has no experimental result.

| ID | Decision | Status |
| --- | --- | --- |
| [ADR-0001](0001-record-architecture-decisions.md) | Record architecture decisions | Accepted |
| [ADR-0002](0002-use-different-physical-systems-for-distinct-controls.md) | Use different physical systems for distinct controls | Accepted |
| [ADR-0003](0003-pin-the-microduck-control-stack.md) | Pin the MicroDuck control stack | Accepted |
| [ADR-0004](0004-fork-action-and-continuation-trajectories-from-saved-state.md) | Fork action and continuation trajectories from saved state | Accepted |
| [ADR-0005](0005-keep-gait-feedback-separate-from-planner-information.md) | Keep gait feedback separate from planner information | Accepted |
| [ADR-0006](0006-preserve-uninterrupted-missions-alongside-restored-branches.md) | Preserve uninterrupted missions alongside restored branches | Accepted |
| [ADR-0007](0007-keep-archived-results-separate-from-revision-work.md) | Keep archived results separate from revision work | Accepted |
| [ADR-0008](0008-track-experimental-exposure-by-start-and-random-stream.md) | Track experimental exposure by start and random stream | Accepted |
| [ADR-0009](0009-retain-per-start-evidence-and-a-second-scorer.md) | Retain per-start evidence and a second scorer | Accepted |
| [ADR-0010](0010-keep-the-physical-pilot-separate-from-simulation.md) | Keep the physical pilot separate from simulation | Accepted |
| [ADR-0011](0011-separate-the-measurement-study-from-the-prediction-study.md) | Separate the measurement study from the prediction study | Accepted |
| [ADR-0012](0012-use-one-layout-for-the-two-companion-papers.md) | Use one layout for the two companion papers | Accepted |
| [ADR-0013](0013-exchange-frozen-forecasts-through-an-explicit-interface.md) | Exchange frozen forecasts through an explicit interface | Proposed |
| [ADR-0014](0014-reuse-physical-prefixes-and-archive-correction-outcomes.md) | Reuse physical prefixes and archive correction outcomes | Accepted |
| [ADR-0015](0015-share-mujoco-outcomes-without-a-runtime-dependency.md) | Share MuJoCo outcomes without a runtime dependency | Accepted |
| [ADR-0016](0016-isolate-the-packet-at-the-correction-boundary.md) | Isolate the packet at the correction boundary | Development interface, synthetic controls and offline trace audit |

## Add a decision

Follow [adr-tools](https://github.com/npryce/adr-tools) and the [local template](templates/template.md). Use the next available four-digit filename from the repository root. The registers have separate counters. When replacing an earlier choice, retain the original evidence, link the two statuses and update this index. For a proposal change the default status to Proposed before committing.

```bash
adr new "Describe one concrete choice"
```
