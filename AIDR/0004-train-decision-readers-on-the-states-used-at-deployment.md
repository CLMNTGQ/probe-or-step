# 4. Train decision readers on the states used at deployment

Date: 2026-12-21

## Status

Accepted

## Context

A decoder calibrated on measured embeddings may fail when planning supplies imagined states.

## Decision

Freeze the encoder and transition. Cross readers fitted on observed versus predicted states at the first and continuation decisions. Keep the eight labelled starts fixed and audit continuation rankings against fixed choices.

## Consequences

A decoder can compensate for a predictor’s errors. The archive audit attributes the failed selector examples to ranking, with the underlying training cause unresolved. Report decoder and dynamics contributions separately.

**Evidence and related documents**

- [research/reader-transfer/README.md](../research/reader-transfer/README.md)
- [revision/AUDIT.md](../revision/AUDIT.md)
- [30fc84e · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/30fc84eca3a39ec48fb4bf0fb73cf411869cd30a)
- [bb1d084 · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/bb1d08434bcbc8b0894c10b80a1fe6c545e0dcfc)
