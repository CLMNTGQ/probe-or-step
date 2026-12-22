# Can the robot tell when to switch?

23 December 2026 · [Design before scoring](packet_design.md) · [Code](../sweep/packet.py) · [Checks](../sweep/test_packet.py) · [Packet outcomes](../sweep/packet/packet.csv) · [Policy](../sweep/packet/selector.csv) · [Calibration](../sweep/packet/calibration.csv)

## Verified progress

We replaced the all-knowing sender in the [four-state example](reveal.md) with a rule that sees only the sensor packet at the fork. The rule selects a fallback when a similar start from another family did better with that fallback. Both candidate commands are fixed from earlier families before the launch. This tests whether recognizing an exception can support action.

After the arc the rule switches in **443 of 92,160** dependent state–query comparisons. It recovers 76 failures, converts 82 successes to failures, and changes no binary outcome on the other 285 switches. After forward motion it switches 37 times with no change in success. Both forecasts and choices remain unchanged when all terminal outcomes on evaluation families are corrupted in the [access test](../sweep/test_packet.py).

## Failures and limitations

**Stop this retrieval rule.** The arc loses six successes against ignoring the packet. Its paired difference is −0.0065 points with a descriptive 95% interval [−0.0488, +0.0347]. The small advantage over the original classifier and the permutation control is inconclusive. The rule neither proves that sensors are uninformative nor establishes that a learned world model would help.

| Arc at fixed motion | Success | Difference of retrieval minus row, points |
| --- | ---: | ---: |
| Sensor retrieval | 22.9004% | 0 |
| First correction only | 22.9069% | −0.0065 |
| Expected random permutation | 22.8645% | +0.0359 |
| Historical floor classifier | 22.8885% | +0.0119 |
| Hindsight with the same two choices | 23.5482% | −0.6478 |

The shared pair could recover 591 successes above the first correction if the better action were always known. Retrieving the most similar history did not deliver this. This comparison differs from the earlier **320/329**. There the oracle chose its pair and its no-message baseline separately for each family with every outcome visible. Here one pair per public context is selected on other families, and its single-command comparator has no access to the realized family. The two gains are not nested bounds.

## Can the initial choice still look good?

Yes. At a five-point fee, predictions from held-out fitting families select the arc on 108 of 720 queries. Its mean predicted gain is −7.543 points and observed gain −7.655. On the 108 selected queries average observed gain is +63.280. On the other 612 it is −20.173. No prediction lands at zero. The first selector gains **9.492 points** over always going forward, but loses **21.969** against an uninterrupted command chosen on fitting families. It beats that command in none of the 144 five-goal averages. Within the restricted two-prefix menu empirical regret is zero at this price. The fixed-motion test shows why this result cannot be credited to sensor-based switching.

## Protocol

Families 256–271 supply 64 states per prefix and setting. Choose the most successful command and the one that covers the most additional failures for each query. If the second adds nothing, keep the first twice. For each of 128 states on families 320–351, find the nearest fitting packet using standardized Euclidean distance on ticks 40, 50 and 60. Use the fallback only if it has strictly higher mean success among tied nearest records. The query contains no simulator identifiers or future measurements. This is the old 60 + 20 tick task. No sample at tick 60 is admissible in a future 50 + 70 decision.

Cross-validation of the initial choice holds out each of the 16 fitting families in turn. At execution only public context and price can affect the first choice. The shuffled result integrates over all permutations of the selected bit within each prefix and query. The 720 queries share the same 32 evaluation families. Intervals use 5,000 family resamples conditional on the fitted rule, with no simultaneous guarantee. The shuffle interval holds each observed switching frequency fixed. No hyperparameter search, neural training, new simulator data or confirmation.

To reproduce, run `bash sweep/verify_reveal.sh` from the repository root with the archived [CPU setup](../sweep/README.md).

## What the world model must add

Predict a measurable consequence of each possible correction from the same history and evaluate the difference on a separate launch. Count harmful switches and rescued failures separately. The current Physical-JEPA forecasts uninterrupted commands only. A future study needs actual switched-action futures and a validated simulator before the two projects can be connected. Keep this simple and unsuccessful retrieval comparator.
