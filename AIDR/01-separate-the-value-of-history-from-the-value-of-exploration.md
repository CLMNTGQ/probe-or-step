# AIDR-01 · Distinguish useful feedback from deliberate exploration

Research question · 21 December 2026

## Context

A robot can benefit from its previous contact even when a dedicated test step wastes time. Better continuation accuracy alone cannot justify the initial motion.

## Decision

Estimate direct and exploratory values before motion. Score both against matched outcomes at the same goal and deadline. Allow ordinary feedback on the free branch. Require benefit after cost, and evaluate separately whether acquiring information required a different first move.

## Consequences and review

A useful reading supports a sensing claim. A movement claim additionally needs a gain over the best free first choices with sensing available. Revisit this distinction when new actions alter the timing or cost of access.

## Evidence

[Initial experiment](../research/microduck-sim/README.md) · [Interventions](05-compare-keeping-correcting-and-probing-as-separate-interventions.md) · [Free ties](07-retain-free-launch-ties.md)
