# Probe duration at a common deadline

We ran the [frozen protocol](protocol.md) on 48 fit and discovery seeds
and 64 independent evaluation seeds. Each reset was crossed with four
contact settings, two first movements, two first-movement durations and
five continuations (8,960 task rollouts). We checked that the 0.50 s
collector reproduced the matching archived trajectories exactly.

## Frozen simulation result

No candidate passed the three-point discovery gate across 2,340
goal–prior cases. The previous boundary target was always scheduled for
reevaluation and was the only goal in the [frozen manifest](selection.json).

| First movement | Bayesian pose only | Bayesian pose and trace | Support lookup | Hindsight ceiling |
|---|---:|---:|---:|---:|
| Walk 0.30 s | 44/256 | 44/256 | 42/256 | 46/256 |
| Roll 0.30 s | 32/256 | 32/256 | 29/256 | 32/256 |
| Walk 0.50 s | 163/256 | 163/256 | 163/256 | 163/256 |
| Roll 0.50 s | 152/256 | 164/256 | 171/256 | 173/256 |

The trace recovered 12 net successes after the standard roll
(+4.7 pp, paired 95% interval +2.3 to +7.4 pp). Anticipating the trace
did not change the Bayesian first choice, which was a 0.50 s roll under
both input sets. Its gain over the discovery-selected adaptive walk was
+0.4 pp (−7.8 to +8.6 pp), below the three-point practical threshold.
The latent predictor chose a 0.50 s walk with both input sets. Its
full-information roll would have tied the walk at 163/256. The
full-selector difference between latent and Bayesian predictions was
−0.4 pp (−8.6 to +7.8 pp) in realized success.

The support lookup receives the true contact setting and uses a frozen
mapping fitted on separate starts. Hindsight checks whether at least
one continuation succeeded in each paired trial. It uses future
outcomes and is a ceiling for the tested menu.

![Paired roll-minus-walk differences at both durations](results.svg)

## Diagnostic follow-up on the discovery resets

The short schedule initially spent the 0.20 s it recovered on additional
active continuation. In a post hoc paired control on 24 discovery
resets (960 additional task rollouts), we moved those 0.20 s to hold
instead. We kept the first gesture at 0.30 s, the continuation commands,
and the 2.20 s deadline. Fork pose, sensor trace and the first 75 ticks
of each branch matched exactly. The fraction with a successful
continuation in hindsight rose from 18/96 to 52/96 for short walking
and from 14/96 to 58/96 for short rolling. These are reachability
diagnostics on discovery resets, with no claim about a deployed
selector.

The active continuation duration blocks much of the short schedule's
reachability at this goal. Fixing it to 1.20 s or making stop time a
symmetric continuation choice is the next controlled design change.
Freeze the menu before testing new starts. Require a reproducible
trace-driven first-action change before training a larger model or
testing transfer. At that point test a distinct contact family, then use
physical reset blocks and independent pose scoring on MicroDuck.

## Reproduce

Use the [pinned environment](../microduck-sim/README.md), then run from
the repository root. The directory variables point to empty scratch paths.

```sh
for duration in 15 25; do
  python experiments/adaptation_sweep/collect.py --rl "$RL" --walk "$WALK" \
    --out "$DEV/$duration" --start 18000 --count 48 --shards 1 --shard 0 --first-ticks "$duration" --walk-and-roll
done
python experiments/adaptation_sweep/timing.py "$DEV" /tmp/timing-selection.json discover /tmp/timing-frontier.csv
for duration in 15 25; do
  python experiments/adaptation_sweep/collect.py --rl "$RL" --walk "$WALK" \
    --out "$TEST/$duration" --start 19000 --count 64 --shards 1 --shard 0 --first-ticks "$duration" --walk-and-roll
done
python experiments/adaptation_sweep/timing.py "$DEV" /tmp/timing-selection.json evaluate "$TEST" > /tmp/timing-results.json
python experiments/adaptation_sweep/plot_timing.py /tmp/timing-results.json /tmp/timing-results.svg
python experiments/adaptation_sweep/collect.py --rl "$RL" --walk "$WALK" \
  --out "$CONTROL" --start 18024 --count 24 --shards 1 --shard 0 --first-ticks 15 --continuation-ticks 60 --walk-and-roll
python experiments/adaptation_sweep/timing.py "$DEV" /tmp/timing-selection.json control "$CONTROL"
```

[Independent estimates](results.json) · [Reachability control](continuation-control.json)
