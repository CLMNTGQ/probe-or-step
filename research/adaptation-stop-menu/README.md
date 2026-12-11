# A symmetric stop-time menu

The [frozen design](protocol.md) gives walking and rolling at each first-movement
duration the same ten continuation options: five commands crossed with
1.00 s and 1.20 s of motion. Every episode ends by 2.20 s. The loader verified
exact equality of the post-first-movement pose and trace features across
continuation lengths.

The 48 development resets and 64 independent evaluation resets yielded
17,920 task rollouts in total. The development grid contained no candidate
that passed the three-point reversal margin. The [boundary target was frozen
before evaluation](selection.json).

## Independent result at the boundary

| First movement | Bayesian pose only | Bayesian pose + trace | True-support lookup | Hindsight 1.20 s | Hindsight either stop |
|---|---:|---:|---:|---:|---:|
| Walk 0.30 s | 126/256 | 127/256 | 127/256 | 132/256 | 138/256 |
| Roll 0.30 s | 137/256 | 144/256 | 146/256 | 153/256 | 180/256 |
| Walk 0.50 s | 159/256 | 159/256 | 159/256 | 160/256 | 162/256 |
| Roll 0.50 s | 150/256 | 160/256 | 163/256 | 164/256 | 184/256 |

![Observed roll-minus-walk success differences at both durations](results.svg)

Adding the 1.00 s continuation increased hindsight reachability after
short roll by 27/256 and after long roll by 20/256 when compared on the
same resets with 1.20 s alone. Hindsight knows which future commands
succeeded. The support lookup knows the contact condition and applies a
continuation mapping frozen on fit seeds. Neither is a deployable policy.

The full Bayesian forecast selected a long roll by just 0.00063 percentage
points. The pose-only forecast selected a long walk. Giving both selectors
the same full feedback at the fork yielded 160/256 and 159/256 respectively.
The measured gain was **+0.4 percentage points** (95% paired seed interval
−7.0 to +8.2 pp). The reproduction does not cross the practical margin and
does not establish a first-action benefit. Access to trace after the same
long roll recovered ten net successes (+3.9 pp, interval +1.2 to +7.0 pp).
A shorter roll outperformed equally short walking with trace, while the
stronger long walking baseline still beat it.

## Where the latent predictor failed

The compact latent predictor selected the short walk under both information
sets. It succeeded in 132/256 cases, 28 fewer than the Bayesian selector
(−10.9 pp, paired interval −19.9 to −2.0 pp). A post hoc reconstruction-only
ablation kept raw fit trajectories in their original contact, gesture and
continuation cells, but encoded and immediately decoded them in the same
12-dimensional PCA space. It omitted the latent mean regression and
residual redistribution, while retaining the same observation likelihoods
and forecast routine. Reconstruction flipped 5.1% of fit rollout labels at
the exact deadline and tolerance rule. This reconstruction alone changed the
first choice to the short walk, reproducing the full latent predictor's
28-success deficit at this goal. This isolates a sufficient failure
mechanism on the current task. It does not estimate generalization for a
new learned representation.

The next predictive representation should preserve the pose trajectory
during the dwell window, heading error and uprightness at the thresholds
used for decision scoring. Compare signed branch value and decision regret
across frozen, unseen goal tolerances before increasing model capacity.
A physical transfer test remains conditional on an independent positive
anticipation result.

## Reproduce

Use the [pinned environment](../microduck-sim/README.md). This example uses
a single shard for clarity.

```sh
for first in 15 25; do
  for stop in 50 60; do
    python experiments/adaptation_sweep/collect.py --rl "$RL" --walk "$WALK" --out "$DEV/$first/$stop" --start 20000 --count 48 --shards 1 --shard 0 --first-ticks "$first" --continuation-ticks "$stop" --walk-and-roll
  done
done
python experiments/adaptation_sweep/stop_menu.py "$DEV" /tmp/stop-selection.json discover /tmp/stop-frontier.csv
for first in 15 25; do
  for stop in 50 60; do
    python experiments/adaptation_sweep/collect.py --rl "$RL" --walk "$WALK" --out "$TEST/$first/$stop" --start 21000 --count 64 --shards 1 --shard 0 --first-ticks "$first" --continuation-ticks "$stop" --walk-and-roll
  done
done
python experiments/adaptation_sweep/stop_menu.py "$DEV" /tmp/stop-selection.json evaluate "$TEST" > /tmp/stop-results.json
python experiments/adaptation_sweep/plot_timing.py /tmp/stop-results.json /tmp/stop-results.svg
python experiments/adaptation_sweep/stop_menu.py "$DEV" /tmp/stop-selection.json reachability "$TEST"
python experiments/adaptation_sweep/diagnose_stop_model.py "$DEV" /tmp/stop-selection.json "$TEST"
```

[Decision scores](results.json) · [Paired menu control](reachability.json) · [Latent ablation](latent-diagnostic.json)
