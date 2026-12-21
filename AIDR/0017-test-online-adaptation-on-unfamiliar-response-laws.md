# 17. Test online adaptation on unfamiliar response laws

Date: 2026-12-21

## Status

Accepted

## Context

A model that detects its own error might update its state from feedback and improve the timing of new readings.

## Decision

Pair adaptive joint-embedding and analytical Bayesian controllers across two simulated laws. Include the same predictor without the auxiliary embedding loss. Swap the purchase policy under a common continuation and inspect identical early observations.

## Consequences

The pooled advantage over adaptive Bayes did not establish the contribution of the embedding term. The two-law advancement criterion failed. Retain the prior studies and avoid a walking transfer claim.

**Evidence and related documents**

- [revision/ADAPT.md](../revision/ADAPT.md)
- [revision/JOURNAL.md](../revision/JOURNAL.md)
- [1c43086 · 2026-12-13](https://github.com/CLMNTGQ/probe-or-step/commit/1c4308671a0f429565f8181ca6434d09130d16bb)
- [de3a8cb · 2026-12-13](https://github.com/CLMNTGQ/probe-or-step/commit/de3a8cb86ed6adb4d1c2acab44c9afb16b6cffdd)
