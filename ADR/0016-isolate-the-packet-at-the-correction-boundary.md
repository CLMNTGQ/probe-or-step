# ADR-0016 · Enforce the sensor cutoff at the correction interface

Development contract · robot evaluation on hold · First recorded 22 December 2026 · Reviewed 30 December 2026

## Context

The historical sparse tick-60 packet would leak future observations into the proposed tick-50 correction. Passing a full trace to both policies makes accidental access possible.

## Decision

Choose the first movement from public context only. For the 50 + 70 interface, deliver a detached read-only copy of the first 50 post-command sensor rows solely to the authorized correction policy. Deliver no packet in the masked arm. Preserve gait feedback and the fitted free comparator. Charge the paid option once.

## Consequences and review

Keep the historical 60 + 20 bank separate. Later samples must not affect either choice. Verify actual sensor timing and clock alignment in the producer before any new robot evaluation. Recheck the contract for any new cutoff or observation shape.

## Evidence

[Interface](../revision/decision_boundary.md) · [Implementation](../sweep/decision_boundary.py) · [Cutoff tests](../sweep/test_boundary.py)

Original records · [ADR-0016](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/ADR/0016-isolate-the-packet-at-the-correction-boundary.md)
