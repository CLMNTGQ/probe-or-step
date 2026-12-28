# 27. Separate launch, floor and packet information at a fixed motion

Date 28 December 2026

## Status

Accepted for development diagnostics only

## Context

The [earlier message bound](../revision/reveal.md) grants family identity before a correction, and the [recent price analysis](0026-test-intervals-at-fixed-motion.md) fixes a different ridge-based policy. The original binary packet might lose useful information before the correction lookup. A historical movement fee can also create a different decision from a reading-only fee.

## Decision

Use every public query and each prefix on the exposed 60 + 20 bank. Within each family block, compare the optimal empirical suffix given no signal, family, exact launch, floor, both hidden labels, the original bit and exact packet equality. Keep evaluator-only partitions separate from the archived actions. For each paired floor conflict count distinguishable packets, distinguishable bits, changed actions and paired successes. Compare actual choices with masked and analytically shuffled choices both at identical motion and with the priced arc versus the stronger free alternative. A useful result must survive both blocks and multiple goals. Do not reuse the tick-60 bit for the [new clock](../ADR/0016-isolate-the-packet-at-the-correction-boundary.md).

## Consequences

[The original rule](../revision/channels.md) solves both sides in nine of 88 arc conflicts. Only one query changes the priced movement decision under both controls at ten points across blocks. This signal is confined to one goal. Keep the payment claim stopped, the existing prior and price grids fixed and A1 separate. The family label can expose shared variation in voltage and placement. Its oracle value must be subtracted when already available at the first choice. Exact packet memorization is an optimistic finite-table comparison. No policy update follows.

**Evidence and related documents**

- [Design](../revision/channels_design.md) · [Scorer](../sweep/channels.py) · [Checks](../sweep/test_channels.py) · [Price grid](../sweep/channels/prices.csv)
