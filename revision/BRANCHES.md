# Keep, correct or take an extra measurement?

**12 December 2026 · Phase 3 exploratory simulation.** Written before new branch collection and fitting. The user authorized a counterfactual follow-up to [the feedback study](FEEDBACK.md). The earlier measurement-purchase primary is unchanged. Reuse the previous development splits, settings, goals and five original fits. The validation data have already been examined. No retuning or test.

## Interventions

After the approach and the original model's first command, the controller sees the initial trace, first command, measured response and original plan. It chooses one of three alternatives.

1. Keep the two original commands.
2. Correct immediately by taking the highest probability two-command plan from a ridge reader with alpha 10, fitted separately for each first command using standardized initial and response traces, clipped probabilities and first-index ties.
3. Insert an extra physical action and pay 0.05 success units. Only then obtain its response and use an equivalent reader trained on the extended branches with that added trace. Also fit a blind reader on the same extended outcomes without that trace. This fourth diagnostic keeps the movement identical and measures the contribution of using the new data.

Use the existing walking pivot command (0,0,1.0) for five 20 ms ticks to match the previous response window. Record all five samples. Keep both 30-tick commands and the final hold. For pushing use the repository's dedicated 7.5 N, 75 ms probe in one extra two-second slot. Add its actual displacement and record its noisy packet. All controllers have two ordinary commands after the intervention. The extra branch extends the episode by 0.10 s or 2 s. The common price is a hypothetical charge for the intervention. No physical energy or latency equivalence is assumed. The blind comparison includes motion and additional elapsed time. It does not isolate a pure mechanical effect.

Collect only the missing branches with identical pre-fork states and verify the original sensor arrays. Reuse reset IDs, pairing physical conditions by reset and pulse noise by draw. Match controller and delay history through the fork. Retain the original fall, pose, yaw and distance checks. Store final results for all suffixes and the last five walking sensor samples or pulse response for each remaining command. Use four-fold cross-fitting by training reset index modulo four for the readers that construct training labels. For validation fit readers on all training starts only. The inherited open-loop proposal itself was trained on the full development training split. No reader or model may select the intervention using the extra observation before execution.

## Models and controls

Train a width-32 recurrent joint-embedding predictor for the three branch values. Encode available history and simulate candidate command sequences in latent space. Use the planned blind suffix for forecasting the probe branch, whose eventual commands depend on the response. Learn the representation of the realized future sensors with a moving-average target encoder. Predict raw branch success and relative differences with squared losses. Apply price only at decision time. Compare with an identical rollout without embedding loss and direct prediction from the same predecision features and candidate descriptions. Use AdamW at 0.003, 40 epochs, batches of 16 starts, EMA decay 0.99 and cosine loss weight 0.25. Use five paired initializations. No validation selection.

Report always keep, correct, probe and blind probe, a training-best constant intervention, ridge and discrete Bayesian branch selection based on training outcome rates conditional on first command and setting. Separately report the previous known-physics grid controller for pushing without an extra movement. The grid has privileged equations and a different suffix policy. Report empirical oracle over the three realized alternatives separately. No claimed optimality beyond these options.

## Reading the results

Use net success on shifted settings. Compare the joint-embedding model against always correct, the direct predictor, ablation and simple alternatives on both tasks. Report policy frequencies, gains and losses from the extra sensor at identical motion, and the effect of performing the extra action with its sensor hidden versus correcting. Include a diagnostic replacing the sensor-informed suffix by the blind suffix only when the selector probes. Compare familiar and shifted settings. Use 5,000 crossed paired descriptive bootstraps of starts and fit indices, conditional on these settings and readers. A one-point improvement with positive lower descriptive limit over each nonprivileged selector and each fixed intervention on both tasks, plus positive lower limits for using the sensor on selected probes, is required to pursue a JEPA-specific claim. A zero probe rate cannot establish an information benefit. Stop after the study, even on failure. No extrapolation to hardware.

## Additional control after inspecting the scores

The fitted pushing reader loses accuracy when it receives the added packet under shift. Check whether the sign also holds for a controller with the known pulse equations. Use the same 81 × 81 midpoint grid on training bounds from the previous study, fixed first command, fixed extra pulse, measured displacement and all 49 possible suffixes. Compare conditional planning with and without the extra likelihood term. Report every setting and both splits. This is post hoc and does not replace any comparison. Use stream 199 only for paired intervals.

## Results · stop at this development study

[Generated comparisons and intervals](BRANCH_TABLES.md) · [Original scores](branches.json) · [Post hoc physics control](branch_check.json)

![Net utility and post hoc decomposition](branches.png)

**The learned three-way selector failed the screen on both tasks.** On shifted walking floors its net utility was 32.42 per 100 against 40.31 for always correcting. On shifted pushing configurations it reached 61.48 against 65.43 for always keeping. Differences from these fixed choices were −7.89 [−14.78, −1.97] and −3.95 [−6.74, −1.47] respectively. These fixed choices were also the best constant policies on training. The selector gained 6.82 [2.06, 12.52] over the direct GRU on shifted pushing but trailed the same rollout without embedding supervision by 0.48 [−3.47, 1.69] points. The comparison does not support a JEPA-specific gain.

### How often did the new information help?

The selector took the extra action in 45/320 shifted walking choices. Hiding the measurement on those same choices turned one success into failure but restored five successes. In pushing the model took the extra action in 327/10,240 choices. The sensor-informed reader rescued seven and spoiled eight compared with the blind reader. These counts include repeated observations of the same start across conditions and fits. Disabling the extra option at the same scores improved net utility by 6.95 points in walking and 0.61 in pushing.

The paired comparison can be decomposed without assumptions about additivity of motion and sensing. Let C be success with immediate correction, B success after the extra movement with its measurement hidden, and P success after the same movement with measurement. The difference in expected net utility is

$$
\mathbb E[P-c-C] = \mathbb E[B-c-C] + \mathbb E[P-B].
$$

The first term includes the change of state, time, price and the response of the corresponding blind continuation policy. The second holds the maneuver and price fixed. It measures the effect of using the available signal with the specified reader. The ridge readers are trained separately with and without that input. Their performance difference can be negative even though an optimal controller could ignore the observation.

- Walking under shift. Allowing the extra pivot reduced the fraction of cases with any successful two-command continuation from 84.38% to 62.50%. The blind branch lost 34.69 net points against immediate correction. Providing its sensor trace added only 0.31 points [−4.38, 4.38].
- Pushing under shift. The extra pulse with its measurement hidden gained 10.79 net points versus correcting immediately. Giving the fitted reader its packet then lost 14.22 points [−19.02, −6.62]. On familiar settings the same input gained 2.58 points. The policies depend on the training distribution. The result is not a negative value of information theorem.

### Post hoc physical comparator

For pushing, the analytic controller saw the same committed first command and response. Its grid approximates a uniform prior over the training ranges of mass and friction. The dynamics and sensor likelihood are known. With no extra movement its shifted success was 90.24%. The extra pulse with its new packet hidden produced 90.40% success before cost and 85.40 net points. Using the packet raised success to 97.96% and net utility to 92.96.

- Hiding the new observation leaves a net change of −4.84 points [−6.27, −2.69] compared with no extra action.
- Updating the prior using that observation adds 7.56 points [3.88, 10.36] at the same motion and cost.
- The combined change is +2.71 net points [0.93, 4.47] after the five-point charge. The unrounded components sum exactly. Within this comparator, the observed average benefit requires using the packet.

Across the four shifted configurations the net changes were −4.69, +13.24, −2.73 and +5.04 points in the [recorded order](BRANCH_TABLES.md). A difference by hidden setting does not show that the controller knows when to probe. This control compares fixed policies. It was added after the original results, uses exact simulator equations and has no corresponding walking replication. The grid can exceed the three-branch hindsight ceiling because it can choose different continuations.

### Implementation and interpretation

[Data construction](branch_data.py) · [Training](branch_train.py) · [Scoring](branch_score.py) · [Controls](branch_check.py)

Each first action and original plan comes from the earlier JEPA-style model before the extra branch exists. At the intervention fork the inputs are the initial packet sequence, first command, its measured response and candidate descriptions. A shared GRU encodes the history. The recurrent models simulate an additional token only on the proposed extra branch and then the two proposed ordinary commands. The direct controls score the concatenated action descriptions at once. The sensor-dependent suffix of the extra branch is unknown at choice time. Its blind proposal is supplied as a proxy, and the realized sensor-dependent outcome provides the label. This mismatch can penalize forecasting. All methods use the same three readers at evaluation, except for the explicitly separate physics reference.

The branch predictor uses sigmoid scores. With residuals between predicted and observed binary success, training minimizes the mean squared residual plus the mean squared difference of residuals over the three unordered pairs. The embedding variants additionally align the terminal representation with the EMA encoding of the realized command-end sensor windows. The target windows come from training only. This is a supervised comparison with an auxiliary embedding loss. No gradients pass through the fixed downstream readers. There is no adaptive forecast of a full distribution over responses. The discrete Bayesian selector uses a Gaussian history model, smoothed first-command counts and empirical branch rates per training setting, with a setting-level fallback for unseen actions. The grid has additional physics knowledge.

Validation consists of 32 previously used walking starts and 512 previously used pulse noise draws, paired across fixed settings. The added branch required 14,336 new simulated walking continuations (6,144 on training resets and 8,192 on development validation resets). All branches, including falls and unreachable cases, remain included. Walking forks occur at 0.90 s and the optional pivot ends at 1.00 s. Pushing forks occur at 4 s and the optional pulse slot ends at 6 s. The shared price is not a measurement of robot operating cost. Intervals condition on training banks and physical settings. They are descriptive and unadjusted for multiple comparisons. No hardware evidence or confirmatory inference follows.

### What remains open

The observed sign reversal between blind and informed extra movement on the physical pushing comparator motivates one question for review. Can a controller predict the gain **before** the pulse using observable history alone, on new physical settings, when compared with always probing and never probing? Require both controls, equal continuations and a second task before a broader claim. No new thesis or primary was selected.

## Reproduction

[Walking branches](branches.npz) · [Branch scores and decisions](branch_values.npz) · [Simulation](branch_generate.py) · [Independent replay](branch_replay.py)

From the repository root use the CPU environment specified in [the consequence study](CONSEQUENCES.md) and its pinned simulator assets. The two archives preserve the command order, reset order and split conventions from that study. The short walking preflight took 7.4 seconds. All pre-fork observations matched at stored precision. Direct replays without restoring snapshots matched every saved signal window and terminal error on 40 sampled extended branches. Independent sums checked all 343 pushing sequences on the eight physical configurations. The checks also compare the immediate reader's plans with the prior study, and change the post-probe plan while asserting invariant predecision inputs.

The first aggregation stopped on a Bayesian probability of 1.0000000000000002. The range assertion now permits 1e-14 overshoot for roundoff. No prediction, threshold, label or selection rule changed. A complete repeat of the original predictor reconstruction and 40 selector fits from the archived banks took 64 seconds with five parallel CPU workers. Every array and both JSON outputs matched. These checks are internal.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
out=$(mktemp -d)
python revision/branch_score.py revision/branch_values.npz > "$out/branches.json"
python revision/branch_check.py revision/branch_values.npz > "$out/branch_check.json"
python revision/branch_report.py "$out"
for name in branches.json branch_check.json BRANCH_TABLES.md branches.png
do
  cmp "$out/$name" "revision/$name"
done

# Refit all selectors from archived branches, including the previous predictors
bash revision/branch_fit.sh "$out/fit"

# Optional full simulation with RL, BAM and WALK set as for the recovery study
PYTHONPATH="$BAM:${PYTHONPATH:-}" python revision/branch_replay.py "$RL" "$WALK"
bash revision/branch_run.sh "$out/branches.npz"
python - "$out/branches.npz" <<'PY'
import sys
import numpy as np
a,b=np.load(sys.argv[1]),np.load('revision/branches.npz')
assert set(a.files)==set(b.files) and all(np.array_equal(a[k],b[k]) for k in b.files)
PY
```
