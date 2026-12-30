# Probe-or-Step · Experiment notes

These notes group historical tests by question. The [revision journal](JOURNAL.md) retains their chronology and [A1](A1.md) remains the draft primary.

The dates below identify the source records. Moving these notes on 30 December 2026 did not create new experiments.

## Memory over several decisions

Sequential pushing and continuous walking tested persistence. A controller can use history while retaining an ordinary first action. The walking ceiling limited the movement claim.

[sequential-pushing](../research/sequential-pushing/README.md) · [active-route](../research/active-route/README.md) · [Source note, 21 December](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0006-test-predictive-memory-across-multiple-decisions.md)

## Forgetting after hidden changes

Adaptive updates helped in pushing. In walking the gate saturated on stable contacts as well, so selective forgetting remains unproven.

[two-timescale](../research/two-timescale/README.md) · [AUDIT](AUDIT.md) · [Source note, 21 December](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0007-test-adaptive-forgetting-under-hidden-changes.md)

## Anticipating a roll observation

Full and blind anticipation used the same motions and deadlines. Mixed movement succeeded on the long routes, but anticipating the roll packet gave no clear utility gain.

[active-route](../research/active-route/README.md) · [Source note, 21 December](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0008-ablate-anticipated-roll-information-at-fixed-mechanics.md)

## Neural contact residuals

The paired utility estimate was +0.0027 per block with an interval spanning zero. Changed choices did not establish a selection benefit.

[contact-jepa](../research/contact-jepa/README.md) · [Source note, 21 December](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0009-predict-contact-residuals-with-a-neural-joint-embedding.md)

## Action menus and deadlines

Changing delivery time and correction rights did not separate the timing policies consistently across the two tasks. Retain the original A1 draft.

[MENUS](MENUS.md) · [TIMING](TIMING.md) · [RECOVERY](RECOVERY.md) · [Source note, 21 December](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0013-test-action-menus-delivery-time-and-remaining-recovery.md)

## Contact information and order

Order affected outcomes. The history-aware planner left little gain over a calibrated filter, which stopped advancement to the next neural stage.

[PREFIX](PREFIX.md) · [MEMORY](MEMORY.md) · [Source note, 21 December](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0014-test-per-contact-information-and-prior-load-order.md)

## Adaptation to unfamiliar laws

The two-law comparison with adaptive Bayes missed its advancement criterion. The pooled result could not isolate the effect of the auxiliary embedding loss.

[ADAPT](ADAPT.md) · [Source note, 21 December](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0017-test-online-adaptation-on-unfamiliar-response-laws.md)

## Command calibration

Neither walking grid changed the chosen branch on the 32 starts. Pushing also missed the joint screen. Keep the transfer and confirmation hold.

[CALIBRATION](CALIBRATION.md) · [calibration_check](calibration_check.py) · [Source note, 21 December](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0020-retain-the-failed-command-calibration-screen.md)

## Time remaining for correction

An extra 100 ms produced disjoint successful corrections on two starts. The public policy bought no measurement at that duration. The original duration remains the control.

[correction_window](correction_window.md) · [Source note, 21 December](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0021-study-the-time-remaining-for-correction.md)

## Privileged correction messages

At the archived fork, the best binary message missed nine successes compared with full information. The average over goals still fell short of five points even with full knowledge.

[reveal](reveal.md) · [packet](packet.md) · [Source note, 23 December](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0024-measure-what-a-correction-message-can-change.md)

## Price intervals

Intersecting the profitable price intervals with the matched masked and exchanged controls left no selected interval at 0–10 points across both blocks. The wider-range exception did not justify changing price.

[price_intervals](price_intervals.md) · [break_even](break_even.md) · [Source note, 27 December](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0026-test-intervals-at-fixed-motion.md)

## Launch, surface and packet identity

The archived policy resolved nine of 88 arc conflicts. The single surviving priced switch under both controls concerned one goal. Keep the historical tick-60 packet separate from tick 50.

[channels](channels.md) · [launch](launch.md) · [Source note, 28 December](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0027-separate-launch-floor-and-packet.md)

## Second reading at a fixed launch

The oscillator supplied a free bit at 40 ms and an optional bit at 100 ms before correction. Some stiffness cases justified payment. Free launch selection removed gains for relaxation. These are known-law controls.

[DESIGN](../fixtures/DESIGN.md) · [fixtures](../fixtures/README.md) · [Source note, 29 December](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0029-value-a-bit-at-fixed-launch.md)
