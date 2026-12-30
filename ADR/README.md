# Probe-or-Step · Architecture decisions

These choices define component boundaries, data contracts, reproducibility and qualification. The register keeps decisions that still govern work, including binding stops.

[AI decisions](../AIDR/README.md) · [Experiment notes](../revision/experiment-notes.md) · [Recording rules](../CONTRIBUTING.md) · [Plan](../nextstep.md)

| ID | Decision | Scope |
| --- | --- | --- |
| [ADR-01](01-use-different-physical-systems-for-distinct-controls.md) | Keep evidence from distinct physical domains separate | Study scope |
| [ADR-02](02-pin-the-microduck-control-stack.md) | Pin the robot and walking controller as a single reference | Robot reference |
| [ADR-03](03-fork-action-and-continuation-trajectories-from-saved-state.md) | Branch from complete state and retain uninterrupted controls | Simulation contract |
| [ADR-04](04-keep-gait-feedback-separate-from-planner-information.md) | Keep gait feedback independent of planner access | Information boundary |
| [ADR-05](05-track-experimental-exposure-by-start-and-random-stream.md) | Track exposure by start, ancestry and random stream | Evidence policy |
| [ADR-06](06-retain-per-start-evidence-and-a-second-scorer.md) | Preserve per-start evidence and an independent scoring path | Reproducibility |
| [ADR-07](07-separate-the-measurement-study-from-the-prediction-study.md) | Own sensing costs, permissions and correction decisions | Study boundary |
| [ADR-08](08-isolate-the-packet-at-the-correction-boundary.md) | Enforce the sensor cutoff at the correction interface | Development contract · robot evaluation on hold |

Shared exchange rules live in [Physical-JEPA ADR-07](https://github.com/CLMNTGQ/Physical-JEPA/blob/main/ADR/07-share-mujoco-outcomes-without-a-runtime-dependency.md). Keep the [consumer checks](../sweep/README.md) here.

Use the [template](templates/template.md) for a new decision. Start at `ADR-01` and number entries consecutively within this register.
