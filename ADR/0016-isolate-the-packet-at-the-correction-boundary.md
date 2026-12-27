# 16. Isolate the packet at the correction boundary

Date: 2026-12-22

## Status

Accepted for development

## Context

The earlier two-tile collector samples ticks 40, 50 and 60 for a correction after tick 60. The proposed Démiurge trial moves this decision to tick 50. Directly reusing the packet would reveal an extra 200 ms.

## Decision

Use a separate interface. The first choice depends only on the two candidate libraries, prior, goal, radius and price. Expose a copy of the first 50 indexed sensor samples to the correction policy when permitted. When masked, keep the same motion and supply no sensor packet to this policy. Gait feedback stays active. Keep fitted free choice B fixed under both permissions.

### Interface review · 27 December 2026

The [development interface](../sweep/decision_boundary.py) fixes the prior at one half for each candidate. The initial scorer receives a public context and returns ten gross success probabilities. The best of the eight constant starts and waiting wins ties against the paid prefix. The fee is a fraction of one success. The evaluator deducts it once when scoring a paid outcome.

Only the second scorer receives the chosen command sequence and either a detached, read-only 50 × 20 packet or no packet. It ranks eight continuations. The reader accepts 50 or 120 indexed rows and validates ticks 1 through 50 before copying. The caller retains the full trace and privileged outcomes. A sensor index alone cannot establish that the producer sampled at the correct physical time.

## Consequences

The original sweep remains independently reproducible. Archived sparse samples cannot stand in for dense traces. Changes after tick 50 must not alter either decision. Check sensor timing and the 70-tick suffix in the coupled simulator before interpreting future results.

Synthetic tests exercised all ten first choices and corrupted later timestamps and measurements. The decisions were invariant. No corrected 50 + 70 outcome was scored. The [historical three-option selector](../AIDR/0025-separate-correction-from-first-choice.md) uses a separate 60 + 20 clock. Do not mix the two menus or reinterpret a price interval from the historical archive as a result of this interface.

**Evidence and related documents**

- [Public inputs and scoring](../sweep/decision_boundary.py)
- [Mutation tests](../sweep/test_boundary.py)
- [Evidence and limitations](../revision/decision_boundary.md)
- [Cutoff tests for all ten choices](../sweep/test_price_intervals.py) · [Reviewed revision](https://github.com/CLMNTGQ/probe-or-step/commit/5544c76954df8cbfa9459b9600df53ce211152da)

### Paired engineering audit · 27 December 2026

Keep [resolution scoring](../sweep/resolution.py) separate from the correction interface. The offline evaluator can check digest-pinned traces against public success masks. It never invokes a policy on the held packs. A standalone replay uses the public masks alone. Test decision sensitivity by mutating synthetic sensor samples and timestamps either side of tick 50. For fixed rules, bound paid and free outcomes per case across both resolutions before averaging, with a single fee in points. Keep those bounds separate from statistical uncertainty.

[Engineering audit](../revision/resolution.md) · [Controls](../sweep/test_resolution.py) · [Verification](../sweep/verify_resolution.sh)
