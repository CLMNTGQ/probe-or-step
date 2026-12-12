# Same evidence, different continuation options

**Phase 3 exploratory amendment 5 · 12 December 2026.** Written before new development collection. Keep [A1](A1.md) unchanged. No confirmatory endpoint change, thesis change, freeze or test. This is a stress test of the forecast behind a purchase decision.

## Intervention

Use exactly the A1 trajectories, decoder, prior distribution, uniform price and tasks. A public constraint limits the continuation menu before purchasing. Replay every unordered pair of distinct continuations with equal weight (120 walking, 21 pushing), using the identical reset, support weights, signal, prior and price across menus. Include the full menu separately and all singleton menus as a zero-value control. One reset remains one sampling unit. A menu restriction changes which actions can be taken without changing the observation channel. Do not select pairs after validation. Some pairs make success impossible. Report those and a descriptive subset in which both supports have a fitted action with success at least 0.20. No restriction is applied to the main pair average.

Use historical A1 fit, calibration and validation banks for fitting (64), calibration (64) and selection (128) respectively. New **development** validation only, walking 2026121700–2026121827 and 512 new pushing noise contexts. Exclusions in SEEDS.md. Reserve development streams 80–99. Keep the 0.2 m/s first motion, 16 continuations, sustained turn25, 1 cm and 10 degrees. Pushing keeps command 1, seven continuations and the same 13 cm goal. No new physical settings.

## Policies and measurement

Use one frozen empirical Bayesian continuation reader for every method, with prior or packet posterior as appropriate. Integrate price exactly as in A1. Compare net utility and purchase fraction. Calibrate a single constant threshold and a global information-gain weight across pairs, and separately calibrate both per menu to test a strong alternative. Optimize over 0 to 1 reward per bit in 0.01 increments. Use the same calibration starts for all. Compare to empirical Bayes using the support-specific success table. For each model evaluate the expected gain of the same reader under its forecast. Clip negative purchase thresholds to zero and cap at 0.4. No method observes the packet before buying. Retain the reader's realized matched purchase benefit as target even if negative.

Report within-reset variation in predicted purchase rates across pairs, and the difference in realized measurement benefit between the highest and lowest Bayesian value pair per reset (ties in lexicographic order). This last contrast uses predictions only and is descriptive. Report equal-weight results by task and paired reset uncertainty. All policies must face the same distribution. Singleton controls require zero predicted measurement benefit for all value models. Information gain can remain positive.

## B pilot

Eight pools of eight independent initializations per task, same fitting data. Learn a one-step outcome model conditional on support and continuation, marginalizing over support in deployment. Two hidden stages (64 then 16 tanh units), linear prediction of a fixed 16-dimensional physical representation plus a logistic success output. The teacher standardizes fit-only terminal coordinates (walking mean dwell x, y and yaw, pushing stopping position) and embeds them by a fixed orthogonal map. Fit a shared linear inverse for position. Optimize mean embedding squared error plus binary cross-entropy, Adam at 0.0003 for 2,000 full-batch updates on support-action means. These give the same gradients as balanced individual observations for these losses. This short development run differs from the planned final training budget. It is not a recurrent model or a JEPA experiment.

Select on the full menu only, using the existing 5% or 0.1 mm tracking tolerance, whichever is larger. Compare minimum error in predicted measurement benefit with minimum embedding MSE. Transfer unchanged to all pairs. Require two eligible models per pool or leave the aggregate B contrast unresolved. Include all candidate scores, winner overlap, and unselected ensemble mean policy results. No significance claim. Use 5,000 descriptive paired resamples of reset IDs and, for selector comparisons, independent pool indices. The fixed banks and the decoder are shared. Do not count individual pairs as independent.

## Results · exploratory simulation only

[Complete numerical record](menu.json) · [Neural training](menu_model.py) · [Scoring](menu_score.py) · [New walking data](menu.jsonl.gz)

**A measurement can change its usefulness when the action options change. A simple calibration for each known pair captures almost all the average benefit in these tasks.** No result here establishes the need for a learned world model.

The walking bank adds 4,096 MuJoCo branches across 128 new resets. The pushing bank adds 512 independent sensor noise and prior draws on two deterministic physical modes. All 23 singleton controls returned exactly zero forecast and realized benefit for the shared reader. For each reset the highest and lowest predicted value pairs were identified before looking at their realized success. The difference in realized packet benefit before price was 22.40 points [19.24, 25.59] on walking and 29.54 [28.33, 30.70] on pushing. These describe extremes, not the expected advantage over all pairs. Information gain in bits is constant across pairs for any given prior and decoder.

### What changes the purchase decision?

Mean net utility × 100 across every two-action menu, including infeasible ones. A price of 0.01 costs one point. All strategies use the same downstream reader.

| Purchase rule | Walk | Push |
|---|---:|---:|
| Never | 21.391 | 27.105 |
| Always | 2.287 | 8.511 |
| One price threshold | 21.401 | 27.130 |
| One information-gain weight | 21.402 | 27.132 |
| Price threshold per pair | 21.556 | 27.624 |
| Information-gain weight per pair | 21.580 | 27.672 |
| Bayesian expected benefit | 21.597 | 27.689 |
| Mean forecast of 64 neural models | 21.595 | 27.689 |

Bayesian expected benefit beats the global information-gain weight by 0.194 points [0.150, 0.238] and 0.557 [0.513, 0.599] respectively. Giving the information-gain rule a separate conversion from bits to reward for each known pair reduces those gaps to **0.0164 points [0.0069, 0.0262] and 0.0164 [0.0135, 0.0194]**. The calibrated baseline uses historical rewards for each pair, so this says nothing about a completely new action set without calibration. The average within-reset range of Bayesian purchase probabilities is 57.70 and 72.04 percentage points. The single information-gain weight has zero range. Calibration by pair restores variation.

### Where the benchmark is weak

Ten pairs on each task never succeeded in validation. Only 18/120 walking pairs and 1/21 pushing pairs met the fitting-only criterion for viable options on both supports. On that subset, Bayesian utility versus pair-calibrated information gain was 38.079 versus 37.976 for walking and 81.460 versus 81.115 for pushing. The latter is a single pair, actions 0 and 2. The other twenty pushing pairs had zero realized measurement benefit. This is a poor setting for claims about broad transfer. On the full menu the Bayesian rule scored 64.615 versus 63.216 for the price rule in walking, and 81.460 versus 80.103 in pushing. These checks do not replace the proposed A1 test.

### B · Selection among neural predictors

All eight walking pools had at least two eligible candidates. The two selectors picked the same model once. The value-error selector gained 0.00019 points [−0.00134, +0.00217] over embedding error across pairs. The value-selected models trailed Bayesian utility by 0.00154 points [−0.00704, +0.00415]. There is no clear advantage. On pushing, seven of eight pools had only one eligible model. The planned B contrast is unresolved. No tolerance was relaxed. The ensemble row includes all models independently of that selection. Intervals are exploratory percentiles conditional on shared training, calibration and selection banks, with no multiplicity correction.

All 128 neural fits predict one terminal outcome for known support-action combinations. They use support labels during fitting and integrate over the hidden state at decision time. They have no experience with a new action primitive or a longer planning horizon. They do not model an entire contact sequence. In particular this experiment cannot establish the value of JEPA.

## Decision and reproduction

Keep A1 unchanged. Record the near tie with calibrated information gain and B's unresolved result. Do not freeze on this evidence. A subsequent transfer design would need genuinely different feasible tasks and a distinction between having calibration data for a menu and having only a physical prediction for it.

Use the environment in [protocol.md](protocol.md) from the root of the review bundle. The first command scores archived forecasts. The optional training step writes only to a temporary copy. The external MuJoCo assets are needed only to regenerate trajectories.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
out=$(mktemp -d)
python revision/menu_score.py > "$out/scores.json"
cmp "$out/scores.json" revision/menu.json
cp -R revision experiments "$out/"
(cd "$out" && python revision/menu_model.py && python revision/menu_score.py > trained.json)
cmp "$out/trained.json" revision/menu.json
# Optional regeneration with RL, BAM and WALK set as for the original benchmark
export PYTHONPATH="$BAM:${PYTHONPATH:-}"
for i in 0 1 2 3 4 5 6 7
do
  python revision/menu_generate.py "$RL" "$WALK" "$i" 8 > "$out/$i.rows" || exit 1
done
cat "$out"/*.rows | gzip -n -9 | cmp - revision/menu.jsonl.gz
```

The first reset replayed all 32 branches byte for byte. The complete score file also reproduced byte for byte. This is an internal check in the same software environment.

A separate extraction of the review bundle reproduced all 128 fits with identical parameter arrays and an identical score file after retraining. Independent third-party replication remains pending.
