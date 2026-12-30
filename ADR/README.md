# Probe-or-Step · Architecture decisions

These choices define component boundaries, data contracts, reproducibility and qualification. The register keeps decisions that still govern work, including binding stops.

[AI decisions](../AIDR/README.md) · [Decision history](../docs/decision-history.md) · [Experiment notes](../revision/experiment-notes.md) · [Recording rules](../CONTRIBUTING.md) · [Plan](../nextstep.md)

| ID | Decision | Scope |
| --- | --- | --- |
| [ADR-0002](0002-use-different-physical-systems-for-distinct-controls.md) | Keep evidence from distinct physical domains separate | Study scope |
| [ADR-0003](0003-pin-the-microduck-control-stack.md) | Pin the robot and walking controller as a single reference | Robot reference |
| [ADR-0004](0004-fork-action-and-continuation-trajectories-from-saved-state.md) | Branch from complete state and retain uninterrupted controls | Simulation contract |
| [ADR-0005](0005-keep-gait-feedback-separate-from-planner-information.md) | Keep gait feedback independent of planner access | Information boundary |
| [ADR-0008](0008-track-experimental-exposure-by-start-and-random-stream.md) | Track exposure by start, ancestry and random stream | Evidence policy |
| [ADR-0009](0009-retain-per-start-evidence-and-a-second-scorer.md) | Preserve per-start evidence and an independent scoring path | Reproducibility |
| [ADR-0011](0011-separate-the-measurement-study-from-the-prediction-study.md) | Own sensing costs, permissions and correction decisions | Study boundary |
| [ADR-0016](0016-isolate-the-packet-at-the-correction-boundary.md) | Enforce the sensor cutoff at the correction interface | Development contract · robot evaluation on hold |

Shared exchange rules live in [Physical-JEPA ADR-0016](https://github.com/CLMNTGQ/Physical-JEPA/blob/main/ADR/0016-share-mujoco-outcomes-without-a-runtime-dependency.md). Keep the [consumer checks](../sweep/README.md) here.

Use the [template](templates/template.md) only for a new decision. Reserve all IDs through ADR-0016, including gaps. Check history before allocating the next ID.
