# 16. Isolate the packet at the correction boundary

Date: 2026-12-22

## Status

Accepted for development

## Context

The earlier two-tile collector samples ticks 40, 50 and 60 for a correction after tick 60. The proposed Démiurge trial moves this decision to tick 50. Directly reusing the packet would reveal an extra 200 ms.

## Decision

Use a separate interface. The first choice depends only on the two candidate libraries, prior, goal, radius and price. Expose a copy of the first 50 indexed sensor samples to the correction policy when permitted. When masked, keep the same motion and supply no sensor packet to this policy. Gait feedback stays active. Keep fitted free choice B fixed under both permissions.

## Consequences

The original sweep remains independently reproducible. Archived sparse samples cannot stand in for dense traces. Changes after tick 50 must not alter either decision. Check sensor timing and the 70-tick suffix in the coupled simulator before interpreting future results.

**Evidence and related documents**

- [Public inputs and scoring](../sweep/decision_boundary.py)
- [Mutation tests](../sweep/test_boundary.py)
- [Evidence and limitations](../revision/decision_boundary.md)
