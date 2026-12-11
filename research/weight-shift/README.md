# Does a third first movement change the value of anticipating feedback?

The [frozen protocol and controller](https://github.com/CLMNTGQ/probe-or-step/tree/47690f3e8e2bf8d2f1d397044e62c2fcfbc14bb9) committed the negative development screen before collecting the independent test. Everything measured here is simulated.

## Physical manipulation

The first 0.5 s requested 0.20 m/s forward, 1 rad/s yaw, or 0.08 m/s lateral from the same frozen gait. A zero-command branch was collected for mechanics only. On 64 held-out starts under two support settings the lateral command displaced the trunk 0.038 cm on average versus 0.046 cm under zero command. The mean per-trial RMS change in left-foot load share relative to the zero-command trace was 2.21 percentage points (pivot 8.35, walk 3.40). The lateral command's share of total left/right normal impulse was 0.99 points lower on average than its zero-command reference. Force is sampled at 50 Hz from sole-floor contacts; these are sampled net normal forces, not full-bandwidth contact impulses. Endpoint displacement does not measure path length or energy.

![Mechanical response and first decisions](gesture-test.svg)

## Decision protocol

Fit on 24 starts, construct an empirical distribution of imagined fork observations using eight disjoint starts, and screen on 16 further starts. Freeze the goal (15 cm forward, 4 cm left, 25°), pose tolerances, schedule, five continuations and all estimation choices. The history is either masked or a matched preview from a separate reset. The preview classifier uses raw proprioceptive summaries. At the fork the latent variant updates the prior using a shrinkage Gaussian discriminant on the frozen 24D sensor embedding. The raw control uses four log-RMS gyro/joint-speed features. The two-state model uses supervised support labels during fitting and a Beta(1,1)-smoothed success table for the action consequences. It does not roll forward the earlier geometry decoder. The deployable continuation receives the actual fork observation in both forecast arms; simulator forces, poses, and support identity are withheld.

Development gate: at least 20% switches, at least 5 pp gain in one channel, and at least one beneficial-condition disagreement selecting lateral under anticipation. The primary latent rule selected no lateral movement under anticipation on development; both rules achieved 32/32 with masked preview. The gate failed. We made no policy adjustment, and ran the planned independent replication as a negative feasibility test. Independent test: 64 seeds × two contact settings × three first commands × five continuations = 1,920 trajectories. Two preview traces per independent preview reset are shared by both forecast rules. The heuristic picks the best constant gesture per preview-availability channel on development, with the same adaptive continuation controller and fixed tie-breaking.

| Latent planner | First decisions changed | Adaptive forecast, adaptive execution | Committed forecast, adaptive execution | Paired wins / losses / ties |
|---|---:|---:|---:|---:|
| Masked preview (primary) | 128/128 | 124/128 | 126/128 | 2 / 4 / 122 |
| Matched preview | 47/128 | 124/128 | 124/128 | 0 / 0 / 128 |

Primary difference −1.56 pp (95% paired seed-bootstrap interval −5.47 to +2.34). The masked adaptive forecast chose pivot, the committed forecast chose lateral. With masked preview, post-pivot feedback alone lifted success by 42.19 pp, from 70/128 to 124/128. Improving continuation after a pivot does not guarantee that it is worth initiating. Known-preview switches can also reflect near-tied scores; compare the scores archived for every seed. The cheap channel-specific latent baseline achieves 124/128 in both channels. The experiment does not show a positive incremental first-action benefit, establish equivalence of policies, or validate physical transfer.

[Trial decisions](test-decisions.csv) · [Discordant outcomes](discordance.csv) · [Paired effect intervals](test-effects.csv) · [Per-start contact metrics](test-mechanics.csv) · [Physical checkout](hardware-checkout.md)

## Reproduction

Use the pinned [upstream walking policy and simulator](../microduck-sim/README.md#reproduce) and [CPU model environment](../world-model-v1/README.md). Historical preview files 10000–10015 for development come from the [prior-information study](../prior-intervention/README.md). The frozen development decisions in this directory suffice to reproduce the heuristic for the test.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for pair in '11000 48' '12000 64'; do
  read -r start count <<< "$pair"
  python experiments/weight_shift/collect.py --rl /tmp/probe-microduck-rl --walk /tmp/probe-walk.onnx --start "$start" --count "$count" --shards 1 --shard 0 --out /tmp/duckshift
done
python experiments/weight_shift/preview.py --rl /tmp/probe-microduck-rl --walk /tmp/probe-walk.onnx --out /tmp/duckshift
python experiments/weight_shift/evaluate.py --part test --data /tmp/duckshift --preview /tmp/duckshift
python experiments/weight_shift/report.py --data /tmp/duckshift
```

For test interpretation, resample entire reset pairs with their associated prior observations. Training seeds, model uncertainty and different gaits are outside these intervals. Before designing another large simulation, use a measured posture or load target in development, characterize its contact response against instrument noise and repeated zero commands, then freeze a new decision test if the mechanism is present.
