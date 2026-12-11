# Physical feasibility checkout (pending)

The [24-row allocation](hardware-checkout.csv) covers three randomized blocks of two supports and four first commands, including zero as a paired mechanical reference. These are engineering repeats for checking the gesture. They do not form the frozen simulation test or the separate 60-trial physical pilot.

1. Calibrate the external camera with surveyed poses and synchronize camera, robot and force acquisition using shared events. Follow the [metrology protocol](../pilot-protocol.md). Log actual onset and applied high-level commands. Record joint/gyro histories during the initial 0.5 s.
2. For a physical left/right load measurement, use independently calibrated left/right normal-force sensing with known contact placement, or equivalent calibrated foot instrumentation. A single whole-platform force reading cannot recover separate left/right impulses by itself. Without this instrumentation, report only observed motion and proprioception; leave foot loads unmeasured.
3. Reproduce the zero, walking and pivot references at the validated operating settings. Check the lateral velocity command interface and replay the recorded lateral command in the robot's supervised operating area once the responsible operator verifies it is supported. Preserve failed trials, interruptions, clock offsets and reset pose.
4. Compute the left-foot fraction of the normal impulse during the first 0.5 s and its difference from the zero command in the same block/support. Report trial-level endpoints and the repeat variability. Select a subsequent gesture on development data only if the response is repeatable and detectable above metrology noise. Use an independent allocation for testing decision benefit.

External reference and force signals are for metrology and scoring. Deployable decisions use onboard measurements only. No robot measurements were collected in this checkout.
