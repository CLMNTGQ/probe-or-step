# Can one observation rescue an open-loop plan?

**12 December 2026 · Phase 3 development replay.** User-approved follow-up to [consequence prediction](CONSEQUENCES.md). All settings and validation outcomes have been seen. The following choices precede fitting the corrections. No new test, parameter search or change to the purchase protocol.

## Opportunity and design

For every original JEPA-style fit, start and setting, commit to the first command of its highest scoring three-command plan. Preserve the same approach, action, hidden state and measurement noise across all methods. The archived shifted results put initial success at 9.375% for walking and 65.43% for pushing. An oracle that knows a successful suffix when one exists could reach 84.375% and 100% respectively. The gap is sufficient to study how much can be recovered. The oracle is privileged.

Reveal the last five samples of command one at 0.90 s in walking, or the second noisy pulse packet at 4 s in pushing. Reuse the pre-existing common noise draw for that slot. Only the executed command's measurement is available. The next two commands must be chosen jointly without any later observation. Preserve all starts including impossible ones, settings, labels, splits and goals. Enumerate 16 walking or 49 pushing suffixes with first-index ties. No price for the new observation in this diagnostic.

## Adaptation and controls

Reconstruct the five original models and verify their archived per-start scores. Freeze the sensor encoder, moving-average target encoder, transition and readout. Write h for the state forecast after the committed action, z for the target encoding of its measured response and e for the difference between unit-length z and h. Learn a zero-intercept 32 by 32 linear map K on training branches only. At inference, update the state to h + K e and roll the remaining actions from it. Update only the state, with no gradients or labels at deployment. Record the cosine mismatch and whether the plan changes. Train the map from zero by terminal binary cross entropy on all suffixes with AdamW at 0.003, batch 16 initial observations including all first actions, 40 epochs. No validation selection.

Compare against keeping the plan, an identically trained map of normalized z alone and a map of normalized h alone. Also test the trained error map with zero error and with the measured response taken from the next physical setting cyclically within each split at the same reset and action. This mismatch is a diagnostic only. Use a one-layer width-32 GRU on the initial trace and first action's measurement, with a command indicator at response time and a direct suffix head. Match training labels, epochs and batches. Include suffix tables conditional on the command, and ridge with alpha 10 on the initial or both measurements. Update a discrete Bayesian filter from one to two packets with the same fitting assumptions as before, using a joint shrunk Gaussian per action in walking. In pushing also update the exact physics grid with 81 × 81 midpoint bins over training bounds. Report grid results separately given its privileged equations.

## Decision and limitations

Focus on paired success gain of error correction versus its unchanged original plan on shifted settings. Count rescues and spoiled successes separately. Check whether observing the correct response beats the mismatched response and the state-only adjustment, and compare with observation-only, direct GRU and Bayesian replanning. Weight settings equally within each split. Use the same five paired fits, complete starts and 5,000 crossed percentile resamples of starts and initialization indices. Report all intervals as descriptive, conditional on the prior data, settings and common first action. No claim of transfer to new populations.

Require at least one point of success gain with a positive lower limit over keeping the plan in both tasks, plus positive lower limits over state-only and mismatched feedback, before attributing a robust gain to the response. A JEPA-specific advantage also requires positive lower limits over observation-only, GRU and both available Bayesian alternatives. Report familiar settings separately. Stop for review after this comparison, including if negative.

## Post hoc question after the comparison

Does cosine mismatch sort correctable failures above already successful plans? Compute AUROC separately within setting and fit on starts with a feasible suffix, counting ties as half. Report equal-cell means and missing one-class cells, with no learned threshold, calibration or new policy. Inspect the fraction of correctable failures where the error update changes either remaining command and the number rescued or spoiled. This analysis does not affect the screen.

## Results · exploratory simulation only

[Generated comparisons and intervals](FEEDBACK_TABLES.md) · [Paired plans](feedback.npz) · [Results by fit and setting](feedback.json) · [Additional checks](feedback_check.json)

![Replanning success on shifted settings](feedback.png)

**Neither task meets the feedback screen.** The response to the first command had measurable value for the analytic pushing controller. This particular latent correction did not reliably recover that value. Its walking performance deteriorated even though most initial failures could still be corrected.

### Where the update fails

- Walking on the two shifted floors. The update changed 20% of plans. Success went from 9.38% to 5.94%, a paired change of −3.44 points [−8.12, 0.00]. Of 320 fit-by-start-by-floor choices, 270 had some feasible suffix and 30 were already successful. Among the 240 correctable failures, the model changed 31 plans and rescued one. It also spoiled 12 of the 30 successes. The forecast-only adapter reached 5.31%, the mismatched sensor reached 10.31%, the direct GRU 47.19%, and a table using only the committed action reached 55.62%. That table picks the best average training suffix per first action and has no access to the response.
- The table achieved 93.75% on the 0.035 s floor and 17.50% on the 0.080 s floor. The corresponding feasible fractions were 100% and 68.75%. These are solver parameters. The shifted average conceals different failures. In the first condition a simple suffix already works for most starts. In the second, even perfect suffix selection cannot repair every first command.
- Pushing on four shifted mass and friction pairs. Success went from 65.43% to 67.60%, a change of +2.17 points [−1.14, +7.07]. Of 3,540 correctable failures the model changed 822 plans and rescued 349. It spoiled 127 successes. Against mismatched feedback the difference was +3.19 points [0.39, 8.04], but against the forecast-only adapter it was +3.19 [−0.24, 8.93]. The identical point differences come from distinct paired outcomes. Evidence for a reliable gain from the new sensor is insufficient.
- The pushing grid with access to the exact simulator equations increased from 86.86% to 90.24% using the response, a paired change of +3.39 points [1.14, 6.74]. This is a within-controller observation comparison. The gap between that grid and the JEPA-style model also reflects their different prior information and models. For the walking filter, adding the window gave zero average gain. Sensor availability alone does not determine the value of feedback.

**Post hoc diagnostic.** Larger cosine mismatch weakly ranked correctable failures above successful plans on walking (mean AUROC 0.571 across 10 setting-by-fit cells). Pushing was close to chance (0.493 over 18 eligible cells out of 20). Two cells had only one outcome class. Within-cell results vary substantially. This scalar error does not supply a validated trigger for changing the plan. The update itself uses the full signed vector. The diagnostic only examines its angular magnitude.

### What the comparison measures

The original predictor maps its initial trace and first command to a 32-dimensional state. The target encoder sees the final 100 ms of the executed walking command or one pulse packet. Only the correction map learns from the suffix labels during fitting. At inference the entire network has fixed parameters. For command a and response w, the update is

$$
h_1 = F(h_0,a), \qquad
e = \frac{E_{\rm target}(w)}{\lVert E_{\rm target}(w)\rVert_2}
    - \frac{h_1}{\lVert h_1\rVert_2}, \qquad
h_1^+ = h_1 + K e .
$$

After this update the model rolls forward twice. The direct GRU receives the measured response along with a one-hot identifier of the first command. All suffixes use the same terminal criterion. The physical parameters are hidden during inference. The discrete filter uses support labels for training. The pushing grid also has privileged knowledge of the pulse equations. The walking Bayesian reference uses the same discrete setting family as in [the previous study](CONSEQUENCES.md). It uses a joint Gaussian with shared shrunk covariance for the initial trace and response given the command. All before/after controls condition on the committed action.

The 32 walking starts and 512 pulse noise draws are the independent development units within each experiment. Paired choices, physical variants and fits are repeated measurements. The error update adds 1,024 parameters to the frozen predictor, whereas the GRU is fitted separately. Latency and total parameter budgets were not matched. The comparison does not establish a unique architectural cause. The data were reused and intervals are conditional. Neither a hardware deployment nor a purchase decision was evaluated.

### Decision

Stop before changing the main protocol. Retain the negative results. The next design question is whether a controller can estimate the **relative success of replacing versus keeping** a specific remaining plan, conditional on the observation and the alternative commands. Prediction error alone does not say which alternative to take. A subsequent proposal should compare against the simple action table and the analytic reference on held-out development families, and report both rescues and spoiled successes. No new objective has been adopted.

## Reproduction

[Base reconstruction](feedback_base.py) · [Sensor alignment](feedback_data.py) · [State update](feedback_train.py) · [Comparators](feedback_references.py) · [Scoring](feedback_score.py) · [Integrity checks](feedback_check.py)

Run from the root using the [previous CPU environment](CONSEQUENCES.md). The walking archive and analytic pulse equations suffice. The model reconstruction uses a new optional return value in the previous trainer. Its original calling convention and results are preserved. No new MuJoCo forks are required.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
out=$(mktemp -d)
python revision/feedback_score.py revision/feedback.npz > "$out/feedback.json"
python revision/feedback_check.py revision/feedback.npz > "$out/feedback_check.json"
python revision/feedback_report.py "$out"
for name in feedback.json feedback_check.json FEEDBACK_TABLES.md feedback.png
do
  cmp "$out/$name" "revision/$name"
done

# Rebuild the five paired fits for both tasks and verify all archived arrays
bash revision/feedback_run.sh "$out/full"
```

The archive includes the first action, remaining plan indices, cosine mismatch and fit seeds. A suffix index is the second action times the menu size plus the last action. Indices start at zero. The first index breaks ties. The score script reads branch labels only for evaluation. All original JEPA-style predictors matched archived per-start scores. Setting the error to zero reproduced every unchanged choice. The checks independently reconstruct flat plan indices and verify the optimal expected value on 240 sampled grid decisions.

A complete internal repeat from the previous development banks took 81 seconds with five parallel CPU workers. All arrays matched exactly. Replaying the paired archive reproduced the JSON files, tables and plot byte for byte. This is an internal check on the same environment.
