# A single physical change for author review

**Proposal only, 14 December 2026.** The [archive screen](WINDOW.md) failed. No bank has been generated, no new seed selected and no thesis changed. This proposal concerns the separate question of moving to learn. [A1](A1.md) is still the draft primary for paying for a reading after fixed motion.

## Why this change?

The robot often has a plan that works in both possible worlds. A better sensor then cannot change the purchase. In the proposed simulation, the same command might produce too little or too much response. A short observation could reveal which correction is needed. It could also consume enough room to make correction impossible. Retain both outcomes. This is a stress test of command calibration. It makes no claim about the prevalence of such errors on hardware.

**Proposed intervention.** After the shared approach, apply one hidden multiplicative gain to every subsequent command along the controlled axis. Pair equal probabilities of under-response and over-response on the same start. Keep a single public condition for each task. Fix the amplitude by the original allowed error divided by the target magnitude on that axis. This defines a benchmark scale before outcome inspection. Physical responses are nonlinear, so this construction does not prescribe a terminal error.

| Item | Walking | Pushing |
|---|---|---|
| Axis and gain | Yaw request entering the tracker, 1 ± 10/25 | Signed applied force, 1 ± 0.045/0.13 |
| Other dynamics | Nominal 0.020 s floor in both members | Nominal linear drag 0.8 in both members |
| Shared history | Same two-command schedule, no gain before the fork | Same approach schedule, mass, friction and noise paired |
| Required result | Original position, heading, upright and dwell checks | Original 13 cm goal, 4.5 cm tolerance and rest checks |
| Optional probe | Same five-tick signed yaw requests | Same signed 7.5 N, 75 ms pulses |
| Main continuation menu | Same two commands from four choices per slot | Same two ordinary pulses from seven choices |
| Development size proposed | 32 fit and 32 disjoint validation resets | 512 fit and 256 disjoint validation objects |

The proposal deliberately uses a single change of mechanism. Keep the old surface and drag studies intact as negative comparisons, without pooling them into the new population. Do not select among gains, sensor thresholds, command subsets or target tolerances on validation.

## Static checks completed before review

[Run the calculation](window_preflight.py) with `python revision/window_preflight.py` in the archive environment. It evaluates command ranges, a monotone duration bound and the proposed branch counts. It draws no samples.

- Walking reaches at most 0.25 m/s and 1.40 rad/s, inside the 0.30 m/s and 1.50 rad/s limits in the [pinned walking interface](https://github.com/pollen-robotics/microduck_rl/blob/5cb94acc14fdaeca0e0e2b20e076b18761db0aaf/scripts/infer_policy.py). Its velocity slot receives the command directly. This checks the interface. Tracking, motor saturation and distribution shift still need measurement.
- With [linear drag](adapt_laws.py), the largest stopping time at each pulse width occurs at maximum gain and minimum mass and friction. The largest duration including coast is 1.276041 s rounded upward over both command grids and both probe signs. The two-second slot is sufficient for the proposed mass and friction ranges from [the signed study](FORK.md).
- After deduplication there are nine walking commands and 13 ordinary pushing commands in the fine menus. Across both splits, two members and three motion choices, the main menus require 6,144 walking and 129,024 pushing branches. Dense totals including these are 31,104 and 419,328. Counts exclude separate diagnostic controls and timing runs. These are counts of potential outcomes, never sample sizes.

## Before collecting any branches

1. Check the command ranges against the pinned walking controller and the pushing slot horizon analytically. Retain physical limits. Stop and record a design failure if the intervention exceeds the supported command envelope, is clipped into indistinguishable actions or invalidates the rest assumption. Do not silently rescale it. Determine the storage and execution budget on development only.
2. Document the gain insertion point and verify that the high-level planner receives requested commands and ordinary history only. Preserve physical feedback and motor state on every branch. The current hidden sign, achieved command, simulator identity, suffix outcome and future reading are prohibited inputs before purchase.
3. Reconcile [used seed ranges](SEEDS.md) with external runs before identifying fresh development starts. Split before branching. Record the exact input hashes, branch order, software versions, seed list, action bounds and tie order before the run. Reserve confirmation for a later decision.
4. Save the full poses, commands, observed response and endpoint errors, including saturation, falls and missed targets. Independently replay uninterrupted trajectories at the boundaries of each split. Retain the original five-point fee, direct-first ties and a training-only one-bit reader per sign. Include a zero-gain-change control and a perfect post-movement reading.

## Decision rule proposed for this pilot

First calculate success and feasibility by enumeration with no neural fit. Report the paired calculation and a disjoint public policy separately. Reuse the [original gate](WINDOW_DESIGN.md) at the specified goals. Show both training-selected direct rules and same-bank direct optima. Require the ten-point state advantage for both comparisons and preserve the original transferred-rule result even if the retrospective one is favorable. Compare the four-neighbor rule with pooled frequencies. Report full minus denied access and full minus masked access with the same motion.

For the discretization check add one midpoint between each distinct pair of ordinary walking command vectors. In pushing add one midpoint in force and duration between each pair of adjacent ordinary commands sorted by force. Deduplicate identical commands, keep the same slots and signs of the optional probe, and evaluate all resulting continuations. Check simulator support first. Use the same starts for both menus. Require the original feasibility conditions to survive both grids in both tasks. Report failures per task and grid.

For a proposed useful gain of one net point, require at least one point of achieved public access gain from the fixed four-neighbor rule and positive use of the reading on chosen motions on both tasks before commissioning a transfer study. This extra screen is conservative and unapproved. It asks for evidence that ordinary inputs can support the decision. It does not bound other controllers.

**Stop if either task fails.** A passing pilot would justify reviewing a transfer protocol. It would supply no evidence by itself for a learned planner. A transfer experiment still needs genuinely held-out physical requirements, matched direct and Bayesian controls, movement-only swaps, latent ablations and separate approval. No validation subgroup can become the primary.

## Editorial preparation without changing the manuscript

| Pages | Reader question | Evidence or decision needed |
|---|---|---|
| 1 | Is the robot buying data after a fixed action, or taking a step to obtain them? | One author-selected question, numbered contributions and the estimate with its interval and simulation scope. |
| 2–3 | What is already known and what would refute the claim? | [Prior comparison](WINDOW_PRIOR.md), one paired example, notation for priors, cost, net utility and sensor access. |
| 4–5 | What could the controller see, and when? | Timeline, sensor mask, matched input and compute budgets, one independent sampling unit per reset or object. |
| 6–8 | Does the primary effect survive both tasks? | One regenerated results figure with uncertainty, strongest comparator, failure breakdown and movement-only control if relevant. |
| 9–10 | What can change the conclusion? | Resolution, horizon, sensor and model ablations, limits of simulation and conclusion. |

Index the earlier negative studies and [claim ledger](claims.csv) in an appendix. Preserve the audit of saturated gates, gesture counts and fixed actions. If A1 remains primary, discuss the signed movement study as a limit on interpretation. No title, abstract, figure or conclusion should imply that JEPA has demonstrated an advantage.
