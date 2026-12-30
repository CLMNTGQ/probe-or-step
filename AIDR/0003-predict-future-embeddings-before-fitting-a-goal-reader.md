# AIDR-0003 · Separate predictive dynamics from the goal reader

Learned-model branch · First recorded 21 December 2026 · Reviewed 30 December 2026

## Context

A direct choice classifier can bypass dynamics. A decoder fitted on observed states may also fail on imagined states even if its labels were correct.

## Decision

Predict action-conditioned future embeddings before fitting a separate goal reader. Freeze the dynamics for reader comparisons. Match the reader’s training inputs to the states available at each decision and cross observed and predicted inputs as a diagnostic. Retain the current-state reader with matched labels.

## Consequences and review

Report transition and ranking errors separately. A reader refit alone cannot establish better dynamics. Review this attribution whenever the training distribution, forecast horizon or deployed state source changes.

## Evidence

[Reader transfer](../research/reader-transfer/README.md) · [Attribution audit](../revision/AUDIT.md)

Original records · [AIDR-0003](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0003-predict-future-embeddings-before-fitting-a-goal-reader.md) · [AIDR-0004](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0004-train-decision-readers-on-the-states-used-at-deployment.md)
