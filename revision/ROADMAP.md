# When should the robot obtain a measurement before its next move?

**Proposed work plan · 12 December 2026 · Phase 3, simulation development.** This plan starts from `main` at commit `6e76ade`. It keeps the question of early access open. The confirmatory comparison still requires approval. The stages follow their dependencies, and each can end the investigation.

## Research question

On a family of trajectories with no prior calibration, does a controller that simulates future corrections make better decisions about paying for an immediate measurement than a controller that predicts the benefit directly from the same data?

The [latest experiment](https://github.com/CLMNTGQ/probe-or-step/blob/6e76ade5794559afbc19edfb51f9d092b4262503/revision/RECOVERY.md) bounds the improvement of a retrospective lookup table over the distance rule at 0.773 points for walking and 0.481 points for pushing. This bound applies to the existing bank, public inputs and downstream controllers. A signal that varies with each contact falls outside its scope. The proposed model would need to exploit observable physical variation missing from the table.

## Stage 1 · Check what the robot knows before it pays

**Proposed deliverable.** Specify the signal, delays and permissible inputs, then produce a small set of paired traces.

- Use the archives to check the code and define controls. RMS summaries alone cannot reconstruct a time series. Record new raw development traces for walking. For pushing, define an observation during the impulse and a later observation of deceleration or slip.
- Build the free signal from a causal prefix of commands, velocities and contacts. Derive the precise measurement by processing information **already acquired** at decision time in more detail. Exclude anything that only becomes physically available later from the immediate option. Treat the price as hypothetical until the hardware cost has been measured.
- Match the initial motion, noise and precise measurement across immediate and delayed delivery. Allow policies to diverge after disclosure. Exclude hidden states, files, simulation identifiers and future observations.
- Describe physical families before examining performance. Cross contact response with actuation delay for walking. Cross mass, friction and available braking distance for pushing. Introduce each change separately and ensure identifiers cannot reveal a combination.
- Compare a null signal, the real prefix, a prefix shuffled within the same context and the full packet. The free signal is useful only if it improves decisions on independent starts. Accurate support classification alone cannot establish that improvement.

**Stopping rule.** If the prefix already reveals all useful information, measure the remaining benefit. If it says nothing about the future correction, retain that finding. Do not tune added noise to favor a network.

## Stage 2 · Measure the room for improvement before training a JEPA

**Proposed deliverable.** Tabulate gains by task and trajectory family. Include infeasible scenarios and failures.

For the first study, retain the previous experiment’s three commands, two delays, price of 0.05 and permitted corrections. Fix a common continuation controller. Replay each start with and without immediate access. For the same history, the paired target is the difference in success minus the price. It can be negative.

Distinguish three levels of evidence.

1. An oracle that knows the physical state estimates the potential gain with privileged access. A per-trajectory selector that sees both realized outcomes is even more optimistic. Neither is deployable.
2. Give the same deployable information to a distance rule, a threshold based on delay and remaining corrections, a Bayesian filter with fitted dynamics and a direct predictor. Evaluate them on families disjoint from those used for fitting.
3. A small reference planner with the simulation equations estimates the contribution of an accurate model. It must reason over a distribution of hypotheses without seeing the true hidden state of the evaluated start. Disclose its privileged access to the equations.

Report familiar settings, unseen combinations of known factors and out-of-range physical parameters separately. Unseen combinations are the first transfer target. Compare rules on the same starts, including those where waiting is preferable.

**Proposed decision.** Retain a working threshold of one point of net success. Before expensive training, require a reference planner advantage of at least one point over the best simple rule selected on an independent split, with a positive descriptive lower bound on each task. Also require an observable advantage over the direct head. If the estimate is too imprecise, revisit sample size before deciding. If simple baselines again reach the ceiling, document where they suffice.

## Stage 3 · Isolate the contribution of latent rollouts

**Proposed deliverable.** Build a shared-encoder prototype and report ablations.

| Variant | What it tests |
| --- | --- |
| Encoder with a direct gain head | How well the robot can decide without simulating future commands |
| Same encoder with one-step latent dynamics | Contribution of local prediction |
| Same encoder with rollouts over several commands | Contribution of anticipating corrections |
| Bayesian physical filter and direct state prediction | Whether a simpler model can match the result |

Use the same examples, labels, announced goals and compute budgets. Give the direct head the future constraint sequence as well. Train a standalone predictor to check whether the shared encoder disadvantages this baseline. Include recurrent policies, RMA, information gain, always pay and always wait in the final comparison.

Simulate the two delivery schedules under the same physical hypotheses. No command may depend on information that remains hidden. First test horizons of one, two and three on the same problem. Extend to four and eight on a separate bench only if the initial result warrants it. Measure cost and latency. If anticipating future outcomes seems beneficial, verify that shuffling futures among comparable contexts removes that benefit.

**Stopping rule.** Better pose prediction alone is insufficient. Recommend the direct head if it matches performance at a lower cost. If the network wins only in calibrated cases, limit the conclusion to those cases.

## Stage 4 · Prepare independent validation

**Proposed deliverable.** Draft a revised protocol, a power analysis and a feasibility report. Stop for human review.

- The candidate primary comparison is latent rollouts versus the matched direct head on previously uncalibrated combinations. Replacing the existing A1 comparison requires explicit approval.
- Measure the difference in net success under the same measurement price and latency cap. Each task must pass separately. The lower bound must exceed zero to establish a positive effect and the chosen margin to establish practical value. In the latter case, size the study under an anticipated gain strictly above that margin.
- Recalculate the target joint power of at least 80% using the final decision rule, varying physical families, initial states and training runs. The previous sample size does not carry over. Plan at least five independent fits and aim for sixteen if affordable. Correct secondary comparisons and publish null results.
- Reconcile the inventory of used seeds and external runs before reserving any test data. Separate design, calibration, development validation and test families. Keep test outcomes closed during design.
- Estimate costs from a short timing run before freezing the design. Paid computation or a run longer than 24 hours requires separate approval.

## Delivery order

The proposed next step is Stage 1. Start with pushing to check when information becomes available and how decisions are calculated. Then record MicroDuck trajectories under the same controls. The first scientific decision comes at the end of Stage 2. A protocol freeze, a single test run, rewriting, independent reproduction and review would follow later. Preserve previous unfavorable results in the archive.
