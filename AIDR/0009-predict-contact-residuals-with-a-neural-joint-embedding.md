# 9. Predict contact residuals with a neural joint embedding

Date: 2026-12-21

## Status

Accepted

## Context

A hand-labelled support model may hide how much state can be learned from the observed motion alone.

## Decision

Combine pose and sensor codes into a 32-dimensional context. Predict future motion embeddings under candidate actions. Compare full and blinded anticipation on the same MicroDuck starts and keep the original paired uncertainty interval.

## Consequences

The utility change of +0.0027 per block has interval [−0.0114, 0.0154]. Decisions can change without verified benefit. The separate continuous-context transfer protocol keeps its original scope.

**Evidence and related documents**

- [research/contact-jepa/README.md](../research/contact-jepa/README.md)
- [paper/main.tex](../paper/main.tex)
- [f3a023f · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/f3a023f429b29570b35b115aa02d55fe2db9d730)
- [0f25f51 · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/0f25f51121c00d35b4fd23af1d494194b1873b6d)
- [0f8f682 · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/0f8f682a2fe5303957f1ee32c719109afc9ca910)
- [721ac39 · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/721ac39b80690c89fbd25d099ce2f3908a03455f)
- [c738b47 · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/c738b47249b4fd7caff27458accad41546ae43ed)
- [30fc84e · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/30fc84eca3a39ec48fb4bf0fb73cf411869cd30a)
