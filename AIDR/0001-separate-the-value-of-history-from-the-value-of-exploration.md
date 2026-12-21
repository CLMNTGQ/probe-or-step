# 1. Separate the value of history from the value of exploration

Date: 2026-12-21

## Status

Accepted

## Context

A controller may exploit a past contact even when a dedicated test step wastes the available time.

## Decision

Measure pre-action forecasts for direct and exploratory branches, then score each against restored outcomes. Allow direct control to use its ordinary feedback. Evaluate the signed gain for the same goal and deadline.

## Consequences

A higher continuation success rate supports use of feedback. Evidence for exploration additionally requires a justified first movement and a gain after costs.

**Evidence and related documents**

- [paper/main.tex](../paper/main.tex)
- [research/microduck-sim/README.md](../research/microduck-sim/README.md)
- [30fc84e · 2026-12-12](https://github.com/CLMNTGQ/probe-or-step/commit/30fc84eca3a39ec48fb4bf0fb73cf411869cd30a)
