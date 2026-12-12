# Continuous MicroDuck pilot

[Protocol](protocol.md) · [Paired results](duck-results.json)

Each of 24 resets runs through eight blocks without resetting the robot between blocks. We cross two contact schedules and five controllers for 240 simulated missions. Every pair of 2.20 s blocks ends at a checkpoint on the same curved route. The switch changes contact time constant at 8.8 s, preserving friction. Ground-truth localization is available. The planner uses an isolated-block empirical trajectory model, a shrinkage LDA response likelihood and receding-horizon tracking. Its local prediction horizon is 2.20 s. The state handed to the next block includes simulator, policy and actuator memory and the estimated contact posterior.

| Controller | Persistent contact | Switched contact |
|---|---:|---:|
| History | 94/96 | 96/96 |
| Latest transition | 94/96 | 96/96 |
| First trace masked | 94/96 | 96/96 |
| First forecast assumes pose alone | 94/96 | 96/96 |
| Known support | 91/96 | 94/96 |

Each column has 24 paired resets. The four checkpoints per reset are correlated. No robot fell. Under persistent contact, dropping history changed four action sequences while masking the first transient changed three. Anticipating that transient changed zero first choices. The high hit rate limits resolution for an adaptation effect. The informed reference still uses a fitted local planner.

## Reproduce

Use the [pinned robot dependencies](../microduck-sim/README.md) and the [shared stop menu](../adaptation-stop-menu/README.md) collector for seeds 20000–20023. Set FIT to the directory containing the four first-gesture and continuation-duration schedules. Set RL and WALK to the pinned source checkout and checkpoint.

```sh
python experiments/sequential_microduck/pilot.py "$FIT" "$RL" "$WALK" /tmp/continuous-duck
python experiments/sequential_microduck/summary.py /tmp/continuous-duck > /tmp/duck-results.json
```
