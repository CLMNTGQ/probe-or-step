# ADR-07 · Own sensing costs, permissions and correction decisions

Study boundary · 21 December 2026

## Context

Study 01 must forecast without a target trial. Study 02 must define when a measurement from a chosen action can legally inform the following decision.

## Decision

Keep the public context, prior, observation permissions, prices, feasible continuations and net utility in Probe-or-Step. Keep the companion forecast model independent. Preserve separate exposure ledgers and domain-specific baselines. Use the shared snapshot contract for physical outcomes.

## Consequences and review

A transfer requires matching action sequences, clocks and a decision that benefits from information. Constant-command endpoints alone cannot authorize it. Reconsider joint execution only after both studies have independent evidence.

## Evidence

[Companion boundary](https://github.com/CLMNTGQ/Physical-JEPA/blob/main/ADR/06-keep-prediction-and-paid-measurement-as-separate-studies.md) · [Shared file contract](https://github.com/CLMNTGQ/Physical-JEPA/blob/main/ADR/07-share-mujoco-outcomes-without-a-runtime-dependency.md) · [Local replay](../sweep/README.md)
