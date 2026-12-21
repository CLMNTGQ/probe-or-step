# 3. Predict future embeddings before fitting a goal reader

Date: 2026-12-21

## Status

Accepted

## Context

A model could learn the final action label without representing how the robot responds to commands.

## Decision

Use a proprioceptive encoder and an action-conditioned transition. In the latent geometry study roll out a 24-dimensional state, fit a separate pose and uprightness reader and compare with a current-state reader using matched labels. Freeze the tested weights during evaluation.

## Consequences

The observed motion replaces the scenario windows only after acting. Gains varied with goal geometry. This experiment separates rollout and readout without establishing a general advantage.

**Evidence and related documents**

- [paper/main.tex](../paper/main.tex)
- [research/reader-transfer/README.md](../research/reader-transfer/README.md)
- [30fc84e · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/30fc84eca3a39ec48fb4bf0fb73cf411869cd30a)
