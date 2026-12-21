# 2. Use a Bayesian reference with explicit information access

Date: 2026-12-21

## Status

Accepted

## Context

A learned rollout may beat a weak controller simply because it receives more information. A physical reference helps quantify how much room remains.

## Decision

Compare with a Bayesian planner on the same branch menu. Report whether it sees the same observations, explicit response hypotheses or privileged outcomes. Include a continuation fixed from training and report the two branch forecasts separately.

## Consequences

Direct motion already succeeded on all 128 held-out trials in the initial setup. The Bayesian reference matched or exceeded the latent planner on both reported goals. A ceiling limits conclusions about selective tests.

**Evidence and related documents**

- [research/microduck-sim/README.md](../research/microduck-sim/README.md)
- [paper/main.tex](../paper/main.tex)
- [30fc84e · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/30fc84eca3a39ec48fb4bf0fb73cf411869cd30a)
