# Symmetric continuation stop menu

## Hypothesis

The previous timing intervention spent all recovered probe time on additional
active movement. Holding the first motion fixed and moving 0.20 s from active
continuation into settling increased the number of reachable trials on
discovery resets from 14/96 to 58/96 for the short roll. The present experiment
tests whether a symmetric stop-time menu can convert that reachability into
prospective value for the first movement.

## Frozen design

- First gesture is walking or +10° roll at either 0.30 or 0.50 s. Each first
  gesture has the **same ten options**, the existing five continuation commands
  crossed with 1.00 s and 1.20 s of active continuation. The remaining time
  through 2.20 s is zero-command hold. No combination has less than 0.50 s of
  hold before the latest deadline. Success scoring and all four contact
  conditions match the previous timing study.
- Crossing both continuations cannot change the initial observation. The
  loader requires exact equality of fork pose and trace features for the two
  stop schedules. Both selectors see the same pose, clock and menu at the
  fork. Only full information includes the transient gyro and joint features.
- Fit on seeds 20000–20023, with the same 12/12 likelihood and response
  dictionary split. The 24 subsequent seeds 20024–20047 are for discovery.
  Scan the same 2,340 goal–prior pairs and always retain the prior boundary
  goal (0° heading, 4 cm position tolerance, 15° heading tolerance, 2.20 s
  deadline, equal support weights). Retain at most one additional candidate
  with a three-percentage-point reversal margin in predicted and measured
  choice, keeping both walking durations eligible.
- Freeze the manifest before collecting evaluation seeds 21000–21063.
  Compare pose-only and full first choices with the **same full continuation**
  applied to both. Measure signed roll-minus-walk gaps, true-support and
  hindsight ceilings, and decision gain of the compact latent predictor
  versus the Bayesian reference. Report paired 95% intervals by seed and use
  the three-point practical margin from the timing study.
- The anticipation claim requires positive gain and a confidence interval
  above zero, plus the expected reversal. Reachability alone and improve-
  ments after the same first move do not meet that criterion. Advance to
  an unseen contact family only after a meaningful reversal replicates.
