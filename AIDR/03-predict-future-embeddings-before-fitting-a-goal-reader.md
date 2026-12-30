# AIDR-03 · Separate predictive dynamics from the goal reader

Learned-model branch · 21 December 2026

## Context

A direct choice classifier can bypass dynamics. A decoder fitted on observed states may also fail on imagined states even if its labels were correct.

## Decision

Predict action-conditioned future embeddings before fitting a separate goal reader. Freeze the dynamics for reader comparisons. Match the reader’s training inputs to the states available at each decision and cross observed and predicted inputs as a diagnostic. Retain the current-state reader with matched labels.

## Consequences and review

Report transition and ranking errors separately. A reader refit alone cannot establish better dynamics. Review this attribution whenever the training distribution, forecast horizon or deployed state source changes.

## Evidence

[Reader transfer](../research/reader-transfer/README.md) · [Attribution audit](../revision/AUDIT.md)
