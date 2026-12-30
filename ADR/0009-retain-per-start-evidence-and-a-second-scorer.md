# ADR-0009 · Preserve per-start evidence and an independent scoring path

Reproducibility · First recorded 21 December 2026 · Reviewed 30 December 2026

## Context

Aggregate success hides whether sensing or motion changed the decision. Replacing older estimates with new diagnostics would also obscure the original claim.

## Decision

Retain the baseline manuscript and evidence separately from revision work. Archive per-start histories, action choices, masks, response probabilities and unrounded errors. Keep independent scoring, archive replay and full recollection distinct. Record later exclusions, approvals, failures and scope changes in the revision journal.

## Consequences and review

Report what each check reproduced. A second calculation on the same starts is not independent replication. Review the contract when a new scorer, evidence format or manuscript revision would change traceability.

## Evidence

[Revision journal](../revision/JOURNAL.md) · [Independent scorer](../revision/calibration_check.py) · [Audit](../revision/AUDIT.md)

Original records · [ADR-0009](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/ADR/0009-retain-per-start-evidence-and-a-second-scorer.md) · [ADR-0007](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/ADR/0007-keep-archived-results-separate-from-revision-work.md)
