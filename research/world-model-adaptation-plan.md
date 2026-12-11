# World-model adaptation and the value of probing

## 1. Audit the existing oracle gate (completed)

Reaggregate the [paired development records](../roll-probe/decisions.csv). Each gesture has 16 reset seeds crossed with two supports. The support-informed mapping and common continuation were selected on 24 separate fit starts. The oracle supplies the support label to the fitted mapping. Its score is an empirical reference for that mapping.

| First movement | Common continuation | Sensor-selected | Support-informed | Paired oracle gain |
|---|---:|---:|---:|---:|
| Walk | 15/32 | 17/32 | 17/32 | 2/32 |
| Roll +10° | 32/32 | 32/32 | 32/32 | 0/32 |
| Roll −10° | 24/32 | 24/32 | 24/32 | 0/32 |

Walking recovered two successes, both on 65 ms support, with no losses. Its fitted continuation changes from index 1 to 3 across supports. Both rolls retain index 2. Positive roll already reaches 32/32 with a shared continuation. Under equal support weighting and the tested goal, the best adaptive first movement is therefore also the best fixed sequence. These records establish room for adaptation after walking and give no first-action gain attributable to anticipation. The CSV contains outcomes for the fitted selectors only. Comparing alternative goals or fitting a new mapping requires the full branch trajectories.

## 2. Collect a decision-sensitive development regime

Reuse the paired collector, pinned simulator and walking policy from the roll study. Save the complete candidate outcomes, first-action observation traces, post-action pose, timing and dwell trajectories. Cross contact response with friction on development starts. Include both roll directions and walking, with identical first decision times. Sweep target heading and tolerance by rescoring common trajectories. For a deadline sweep, retain time-resolved trajectories and require the complete dwell window before each deadline.

Fit one shared continuation and one support-conditioned mapping per gesture on fit starts. Score both on disjoint development starts. Compare oracle-adaptive probe with oracle-adaptive walking, as well as the best fixed sequence across all gestures. Freeze the smallest interpretable regime that has different preferred continuations, positive paired support-conditioned gain and room for a first-action decision. Require the gain to survive a stronger common baseline with access to pose and clock. Keep ties and failed regimes in the report. Freeze support weights, practical effect sizes, action menus, tie breaking and split manifests before independent evaluation. If the gate fails, report the boundary and revisit the action menu before fitting a new model.

## 3. Implement and validate context adaptation

Start with discrete dynamics contexts and a likelihood head for the onboard response conditioned on the initial state, first command and context. Freeze encoder and transition weights. Check on fit data whether the transition actually responds to context. If it does not, fit an explicit low-dimensional conditioning module on development data and freeze it before evaluation. Update context from the realized gyro and joint trace after either walking or probing. Roll out the same continuation menu and score predicted terminal poses with the same deadline. Reserve ground-truth support labels for training, diagnostics and oracle evaluation.

Evaluate context probability calibration, terminal pose prediction and continuation switches separately. Compare posterior updates against a frozen prior and against a pose-and-clock-only selector after the same first movement. Supply all selectors the same candidate commands, elapsed time and post-action pose.

## 4. Evaluate first-action anticipation prospectively

Freeze three selectors on development data: fixed first action and fixed context, fixed first action with context update, and first action selected by expected downstream value with the same update. Select the fixed first-action baseline on development, and include adaptive walking explicitly. Score all selectors on paired new starts, including an independently varied dynamics condition. Report success differences and regret, selection frequencies, paired wins and losses, and forecast calibration by branch and by prespecified gain band. Cluster uncertainty by reset seed and retain support weighting. Charge actual planning time when evaluating deployment. Draw conclusions about anticipation from realized policy gain over the strongest frozen adaptive baseline.

## 5. Run the physical feasibility pilot and update the paper

Use the existing 60-trial randomized pilot to measure reset variability, sensor separability, independently scored terminal pose and onboard decision latency. Set the confirmatory sample size from pilot variability and run the adaptive policies on separate sessions. Update the mechanism diagram, the oracle and selector comparisons, calibration plots and the manuscript PDF when measurements are available.

## First MuJoCo sweep

Ran 40 new seeds (15000–15039), four supports, three first movements and five continuations: 2,400 task rollouts. Used the original goal and deadline. Fit on the first 24 seeds and scored the last 16; each row has 64 outcomes clustered in 16 reset seeds. The floor sliding-friction multipliers were 0.6 and 1.0. Trajectories were finite and changed with friction at both time constants.

| Gesture | Common continuation | Support-informed | Paired wins | Paired losses |
|---|---:|---:|---:|---:|
| Walk | 25/64 | 29/64 | 4 | 0 |
| Roll +10° | 64/64 | 64/64 | 0 | 0 |
| Roll −10° | 36/64 | 40/64 | 4 | 0 |

The original goal still fails the anticipation gate. The positive roll uses continuation index 2 under all four supports and reaches the ceiling. The walk and negative roll provide settings for a continuation adaptation test. Re-score heading, tolerance and deadline on development trajectories before selecting a new goal for independent evaluation.

Use the pinned environment in the [simulation archive](microduck-sim/README.md), then run:

```sh
python experiments/adaptation_sweep/collect.py --rl /tmp/probe-microduck-rl --walk /tmp/probe-walk.onnx --out /tmp/adaptation-sweep --start 15000 --count 40 --shards 1 --shard 0
python experiments/adaptation_sweep/analyze.py /tmp/adaptation-sweep
```
