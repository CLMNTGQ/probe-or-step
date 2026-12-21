# 19. Bound the value of the current menu before further training

Date: 2026-12-21

## Status

Accepted

## Context

A narrow tolerance might make one goal infeasible while a loose tolerance lets one continuation succeed in both worlds.

## Decision

Sweep the archived tolerance window with two arithmetic checks. Retain the original goals and inspect the four-neighbour rule using public histories. Mark all rescored cases as exposed development observations.

## Consequences

Even perfect revelation reached at most 4/64 walking switches at any shared tolerance on this bank. Searching more tolerances on these starts cannot provide a fresh test.

**Evidence and related documents**

- [revision/WINDOW.md](../revision/WINDOW.md)
- [revision/WINDOW_NEXT.md](../revision/WINDOW_NEXT.md)
- [d91d5f3 · 2026-12-14](https://github.com/CLMNTGQ/probe-or-step/commit/d91d5f31c11b329c960aa61432b902c5b0f9f0b9)
- [a97bc06 · 2026-12-14](https://github.com/CLMNTGQ/probe-or-step/commit/a97bc06333ebe6f2a257108f5433ee79abaf78b1)
- [023eb68 · 2026-12-14](https://github.com/CLMNTGQ/probe-or-step/commit/023eb6896debb280984a92508f1184e7ccf155de)
