# Does the transient change the first decision?

We compared walking with a +10° roll. At the fork, both policies receive the
same simulator pose (position, heading and uprightness), elapsed time and
continuation menu. Full information adds the last 20 ticks of gyro and
joint RMS features. The clock starts before the first movement. Both
initial movements last 25 ticks. Each goal uses a 10-tick dwell and an
uprightness floor evaluated up to its deadline.

![Development sign map for roll minus walk](frontier.svg)

## Design

- **Fit** used seeds 15000–15023. Class likelihoods used the first 12, and
  the remaining 12 supplied a separate dictionary of imagined responses
  for each support and first gesture. The reference predicts continuation
  success by scoring the fit trajectories for each goal. A posterior over
  the four support classes combines the candidate observation with the
  supplied support prior. Each continuation score marginalizes that
  posterior. The pre-action score averages the best continuation's
  predicted success across imagined responses, weighted by the same prior.
- **Discovery** crossed 468 goals with five priors on 16 development seeds
  (15024–15039). The grid held position target at (15 cm, 4 cm) while
  varying heading, tolerances and deadline. One prior was uniform, and
  the others put 70% on a single support. A regime needed forecast and
  observed margins of at least two percentage points in the prescribed
  directions. There were 847 walking cases, 716 movement-advantage cases,
  and two trace-reversal candidates. The regime selection gives priority
  to the uniform prior, then to the strongest minimum margin. Each
  selected case uses the uniform prior.
- **Independent evaluation** used [three frozen scenarios](selection.json)
  and seeds 17000–17063, crossed with four supports, three collected
  gestures and five continuations (3,840 rollouts, including the excluded
  negative-roll gesture). Each first gesture has 256 paired outcomes per
  scenario. Intervals use 5,000 bootstrap samples clustered by seed, with
  all goals and support conditions kept together. They are conditional on
  the chosen goals, fitted policies and simulator.
- **Latent comparator** replaces the reference's empirical outcome table
  with 12-dimensional trajectory predictions learned from the same fit
  data using PCA, context-and-action-conditioned ridge means and within-
  action pooled latent residuals. It uses the same pose, trace, likelihood
  and imagined response dictionary. It is a compact prototype. The
  previous RSSM has a different action interface and was not evaluated.

## Results

| Frozen goal | Pose-only observed roll minus walk | Full-information observed roll minus walk | Full-information Bayesian forecast |
|---|---:|---:|---:|
| Walk favored | −92.6 pp | −92.6 pp | −96.8 pp |
| Roll already favored | +88.7 pp | +89.8 pp | +89.5 pp |
| Candidate trace reversal | −7.4 pp | −1.2 pp | +2.1 pp |

In the reversal candidate, roll success improved from 133/256 with pose
to 149/256 with pose and trace. Walk success was 152/256 with either
input. The measured full-information gap had a 95% paired interval of
−7.8 to +5.9 pp. The predicted switch from walking to rolling was therefore
unconfirmed on the independent sample. A post hoc check supplied the true
support to the same fitted continuation table at each fork. At this goal
that yielded 151/256 for roll and 152/256 for walking. This oracle uses the
true label with a fixed learned continuation mapping; it does not know
future outcomes.

The Bayesian full-information first-action selector gained 30.9 pp against
the development-selected fixed roll, with a 95% interval of +29.7 to +31.9
pp. Goals were equally weighted and both selectors used the same full
continuation. Nearly all of the gain came from the clear walking regime.
Against the pose-only first-action selector, with both methods using full
information for continuation, anticipating the trace changed the first
action only in the reversal candidate. The aggregate effect was −0.4 pp
(−2.6 to +2.0 pp). This second comparison isolates the contribution of
anticipating the trace to first-movement choice within the tested design.

The [latent predictor](latent-results.json) chose walking in the reversal
candidate, with predicted and measured full-information gaps of −17.1 and
−2.0 pp respectively. Its first-action choices were identical with and
without anticipation of the transient. It therefore provides no evidence
of incremental decision gain from anticipating the trace, and its
probability gap was less accurate near the boundary than the
[Bayesian reference](bayesian-results.json).

The result supports online continuation adaptation. The hypothesized
first-action reversal remains open. All four support settings were in
development. A stronger follow-up can vary the duration of the probe with
a shared absolute deadline, reserve fresh starts for the next test, and
evaluate held-out dynamics only after obtaining a measurable reversal.

## Reproduce

Use the [pinned simulator environment](../microduck-sim/README.md).
From the repository root, collect the development and independent starts:

```sh
python experiments/adaptation_sweep/collect.py --rl /tmp/probe-microduck-rl --walk /tmp/probe-walk.onnx --out /tmp/adaptation-dev --start 15000 --count 40 --shards 1 --shard 0
python experiments/adaptation_sweep/frontier.py /tmp/adaptation-dev /tmp/selection.json discover /tmp/frontier.csv
python experiments/adaptation_sweep/plot_frontier.py /tmp/frontier.csv /tmp/selection.json /tmp/frontier.svg
python experiments/adaptation_sweep/collect.py --rl /tmp/probe-microduck-rl --walk /tmp/probe-walk.onnx --out /tmp/adaptation-test --start 17000 --count 64 --shards 1 --shard 0
python experiments/adaptation_sweep/frontier.py /tmp/adaptation-dev /tmp/selection.json evaluate /tmp/adaptation-test --start 17000 --count 64
python experiments/adaptation_sweep/latent_frontier.py /tmp/adaptation-dev /tmp/selection.json /tmp/adaptation-test --start 17000 --count 64
```
