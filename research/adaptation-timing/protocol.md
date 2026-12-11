# Does a shorter diagnostic movement pay?

The previous reversal candidate gave 149/256 successes with adaptive
roll and 152/256 with adaptive walk. Supplying the true support to
the fixed fitted continuation table changed the roll count to 151/256.
The next test changes the first-action duration before training a more
expressive predictor.

## 1. Manipulate the cost of the first movement

Cross first gesture (walk or +10° body roll) with duration (0.30 or
0.50 seconds). Both first actions have the same two timing options.
The continuation uses the same menu and ends at 1.70 s in every branch.
The resulting active continuation lasts 1.40 or 1.20 s respectively.
The zero-command hold lasts 0.50 s in both. Goal deadlines of 1.90 to
2.20 s are absolute and share the same start of clock. This contrast
measures the effect of changing the time allocation, which can affect
mechanics, information and the continuation. The trace intervention
isolates the incremental effect of using transient observations at each
fixed allocation.

Branch all four cases from the same reset and use both contact time
constants crossed with both friction multipliers from the previous
test. The pose-only and full variants share position, heading,
uprightness, clock and menu. The full variant adds log-RMS gyro and
joint features over the last up to 20 first-movement ticks. The
shorter cases use 15 ticks. Contact force and support IDs are excluded
from the two deployable selectors.

## 2. Freeze before evaluation

Fit likelihoods on resets 18000–18011, use 18012–18023 as the
response dictionary, and fit continuation geometry on all 24.
Use resets 18024–18047 for discovery. Score the previous 2,340
goal–prior cases. Always reevaluate the previous near-boundary goal
(0° heading, 4 cm position tolerance, 15° heading tolerance,
2.20 s deadline, uniform prior). Add at most one new candidate with
the largest minimum margin. A candidate must favor walking with
pose-only inputs and the same roll with full inputs in its forecast
and measured comparisons, with at least three percentage points
of separation in all four comparisons. Both walking durations are
eligible. The fixed adaptive walking comparator for each frozen
scenario is the best on discovery data with full feedback.

Freeze target, prior, forecast actions and strongest walking duration
before collecting 64 independent resets 19000–19063. Retain all
frozen scenarios, including null and adverse results. This is a
simulation decision test conditioned on a selected goal. A narrow
interval crossing zero remains an inconclusive sign result.

## 3. Measure anticipation and compare models

Estimate the same-duration roll-minus-walk gap with pose and trace
separately. Also compare the full-information chosen first action
with the action chosen by the pose-only forecast when both actions
receive the full continuation. This is the primary contrast for
the value of anticipating the trace. The absolute gain against the
discovery-selected adaptive walk checks whether acquiring information
pays against the best frozen walking duration. Report paired,
seed-clustered 95% intervals, absolute success rates and signed
forecast errors. Require an estimated gain of at least three points
and a positive interval lower bound for a positive anticipation
claim, with walking favored with pose only and roll favored with
trace. Report the true-support lookup as a feasibility reference.
It supplies support to a frozen mapping and has no access to later
trial outcomes.

Compare the action-conditioned latent geometry predictor and the
Bayesian lookup using the same likelihood model, response dictionary,
observations and action budget. The latent predictor should improve
absolute decision value or signed forecast error near the boundary
to motivate a stronger model. If the oracle has no material gap and
the anticipation contrast fails, revise the physical task or probe
before expanding model capacity.

## 4. Test transfer only after establishing the decision effect

When the simulation gate passes, repeat with independently varied
dynamics and fresh seeds. Freeze the supported range of condition
shifts and report decision regret on that set. Then use the physical
pilot to estimate reset covariance, time to settle and actual onboard
sensing and planning latency. Randomize first movement within
specimen and session, use independent camera scoring and set the
confirmatory sample size from pilot variance. Keep the mechanism
claim and the robot transfer claim separate until both are tested.
