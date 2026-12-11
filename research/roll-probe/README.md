# Does an informative roll change the next decision?
![Matched MuJoCo branches and decision timing](decision.png)

A diver can sample an unfamiliar board before committing to a jump. MicroDuck can sample a support before walking. Its ordinary first step is also informative. The question is whether sensing changes the continuation enough to repay the probe's opportunity cost.

## Development experiment
The [design](design.md) specifies +10° and −10° stationary body-roll requests, forward walking and a zero-command force reference. The two support time constants change MuJoCo contact response. They are simulator parameters, not measured properties of physical materials. All 1,200 task trajectories share the original target, deadline and five-command continuation menu. The 24 fit starts and 16 development starts are disjoint. The table counts successes out of 16 at each support. C indicates a common continuation selected on fit data, A a continuation selected using the gesture's observed gyro and joints.

| Gesture | 20 ms C | 20 ms A | 65 ms C | 65 ms A | Support labels correct |
|---|---:|---:|---:|---:|---:|
| Walk | 15 | 15 | 0 | 2 | 32/32 |
| Roll +10° | 16 | 16 | 16 | 16 | 32/32 |
| Roll −10° | 11 | 11 | 13 | 13 | 32/32 |

![Foot load, support recognition and success](results.png)

Both rolls selected continuation index 2 on both supports. Walking selected indices 1 and 3. Indices are zero-based in the existing five-command menu. Each gesture used a separate shrinkage LDA fit on the log RMS of 31 onboard channels. Oracle support identity at the fork gave identical decisions to this classifier on development. The positive roll with a fixed continuation reached the ceiling. At this target the benefit of the movement survives removal of feedback. The development gate failed. The matched/ambiguous/stale-history intervention, recurrent comparison and physical trial were not run for this menu.

## Reproduce
Use the upstream revisions, ONNX checksum and physics environment in [the simulation archive](../microduck-sim/README.md). From the repository root, with the BAM package and MuJoCo environment on the Python path, run:

```sh
python experiments/roll_probe/collect.py --rl /path/to/microduck_rl --walk /path/to/velstand.onnx --out /tmp/roll-data --start 14000 --count 40 --shards 1 --shard 0
python experiments/roll_probe/analyze.py /tmp/roll-data research/roll-probe
MUJOCO_GL=egl python experiments/roll_probe/illustrate.py /path/to/microduck_rl /path/to/velstand.onnx research/roll-probe
```

[Per-start paired decisions](decisions.csv) and [time-resolved load-share contrasts](load-traces.csv) accompany the figures. Force data is used for scoring mechanics only. Trial-level files contain first-gesture observations, bilateral force samples, pose, final dwell and minimum uprightness for each task branch.
