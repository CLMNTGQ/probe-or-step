# Do later readings add useful information to the first recorded sample?

28 December 2026 · Development protocol before calculating the new contrasts. The [launch audit](launch.md) and [menu ceilings](menu-capacity.md) are known. The original controller has two saved corrections per query. No new decoder, fitting, parameter choice, motion, family, fee or hardware result.

## Fixed intervention

Keep the exposed 60 + 20 archive and historical motor mapping. The arc or forward movement always lasts 1,200 ms and the correction lasts 400 ms. At 50 Hz the stored packet contains 20 sensor values each at ticks 40, 50 and 60. The earliest reading at 800 ms is already partway through the movement. There is no settled reading. Evaluate the original decision at tick 60 while varying the visible prefix of the packet. Never use tick 60 for the separate 50 + 70 study.

Reconstruct the archived linear binary decoder from its original fitting moments on 256–271. Withhold later coordinates by substituting the original training center so they contribute exactly zero to the centered score. Keep the two saved bit-conditioned corrections. First compare the full packet against 800 ms. Separately compare 1,000 against 800 and 1,200 against 1,000. For each, count changed bits and actions, failures recovered and successes lost, including every tied, failed and duplicated A/A case. Check that the full-packet decisions reproduce the archived scores. Exact ties map to bit zero. Masking parts of a fixed decoder can hurt even when a different decoder could use the earlier readings.

## Isolating incremental information

At each transition retain every earlier reading exactly. Exchange later readings uniformly only among states sharing **all** earlier coordinates, within each fixed context and family block. Compute the expectation analytically. Earlier contributions are then identical within each class, so this is equivalent to shuffling the later bit-conditioned corrections inside that class. Record how many classes can actually split. If earlier readings already identify a state uniquely, a later change in the bit cannot establish that the additional information was necessary. No tolerance, noise scale or rounding is selected from the observed outcomes.

Separately compute the best retrospective success of a common correction for each exact early or late observation class, restricted to the same two saved choices. The gain between those optima is the value of refining the observation partition for this finite uniform table. It need not bound the gain of an imperfect decoder over its own earlier behavior. Exact float distinctions can encode family and launch. This calculation cannot establish identifiability on other starts.

## Pricing, denominators and stop

Score both prefixes, all 720 public queries each, and exposed blocks 320–335 and 336–351 separately. Each query and block weights 16 families, two launches and two floor slots uniformly. All 64 hidden states stay in the denominator. First charge for the extra readings only. Require strict gain over the earlier decoder and conditional shuffle, then over masking the whole packet and a whole-block shuffle, at the same query in both blocks. Use 0, 1, 5 and 10 points. Report per goal and after equal goal averaging. Separately charge once for the complete arc against the stronger of the full forward and fitted uninterrupted choices. Count wins, surviving wins with the earlier decoder, reversals in both blocks and reversals among the original fit-only selections. Keep the movement charge distinct from the incremental fee.

Stop the late-reading claim without net access gain against all controls across blocks and multiple goals. Do not select a new price, cutoff or model. The fixed lookup and historical sensor precision can both constrain this diagnostic. On a qualified new bank a pre-movement reading and independent launches will be needed to test information beyond the state already available. Confirmation and model transfer remain closed.
