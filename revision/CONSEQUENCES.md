# Can the contact trace predict which commands will leave no correction?

**12 December 2026 · Phase 3, exploratory simulation.** Specification written before new data and fitting. The user requested the next diagnostic on consequences, correction and dynamics transfer. The earlier purchase screen failed. Do not train a purchase policy, change A1, select new test seeds or interpret this study as a confirmatory comparison.

## Design

Use the complete initial observation, acquired by 0.50 s on walking or the end of the calibration slot on pushing. Predict success for every three-command sequence. For each prefix of length one or two, predict whether at least one suffix still succeeds on that simulated branch. A prefix with no successful suffix is irrecoverable within this menu. A successful suffix may require privileged knowledge. The label is an existence check. No future measurements enter the deployed predictor.

- Walking. Recover missing training signals by replaying the first 48 recovery starts for floor solver settings 0.020 and 0.065 s. Require exact agreement on archived terminal errors. Record the last five four-channel samples of each command as training targets. Use 32 new paired development starts under both familiar settings and 0.035 and 0.080 s, respectively interpolation and extrapolation in this training split. No fixture or lag intervention. Keep all 64 branches, original turn25, sustained 1 cm, 10 degrees and fall check. No waypoint restriction. Times from approach start are 0.50, 0.90, 1.50 and 2.10 s, hold ends at 2.60 s.
- Pushing. Use the existing four mass/friction pairs for training and familiar validation and all four UNSEEN pairs for shifted validation. These are familiar to the project. Give no mass or friction to any deployed predictor. Use all 343 sequences and the same 13 cm goal and 4.5 cm tolerance. Calibration command 1, three two-second slots, noisy packet after each pulse. This sensor is a vector, with no manufactured order. Train on 128 independent noise draws per mode and validate on 512, paired across modes. Common future noise within a draw and command stage. The analytic outcome is deterministic at a fixed mode and sequence.
- Validation blocks are complete reset IDs or noise draws. No tuning on validation or removal of difficult cases. Settings are fixed, independent units are starts, not command branches. No fresh task discovery claimed.

## Comparisons

Use a constant success table, ridge (alpha 10) on the last sample, log RMS and ordered samples for walking, and full packet ridge for pushing. Add a continuous Bayesian filter over training settings using Gaussian evidence with shared shrunk covariance for walking and the original Gaussian pulse model for pushing, then marginalize the same training outcome tables. Support labels for fitting this comparator are privileged. Compare an independent direct GRU, an action-recurrent predictor without embedding loss, and a small joint-embedding predictor with a moving-average target encoder of future sensor windows. Direct prediction receives the complete allowed action prefix at once. The recurrent transition reads one command at a time. Use the same binary labels and full action trees. A direct auxiliary control also predicts future embeddings. This is a supervised diagnostic of a JEPA-style auxiliary objective. The previous timing gate still applies to any learned purchasing experiment.

Before fitting, fix five paired initializations, width 32, AdamW at 0.003, batch 16 initial observations, 40 epochs, no validation selection. Equal mean binary cross entropy per horizon, with mean cosine loss weight 0.25 for the two auxiliary variants, EMA decay 0.99. Standardize on training only. Report parameters, embedding dispersion and prediction sensitivity to permuting action identities. No tuning of architecture, price or outcomes.

## Interpretation

Focus on terminal Brier loss across all sequences in shifted settings, weighting settings equally. Also report Brier for both prefix lengths, actual success of the highest scoring sequence and frequency of selecting an irrecoverable prefix. Use lexicographic ties. Report the same summaries on familiar conditions. Pair all methods on the same starts. Average metrics over fits, never ensemble the decisions. Use 5,000 crossed reset and initialization resamples for descriptive 95% intervals on differences. Separate fit results and settings. The fixed number of physical settings limits the scope of any inference.

Continue toward a rollout claim only if the embedding rollout lowers shifted terminal and two-command Brier relative to the Bayesian filter and direct GRU on both tasks, with upper descriptive limits below zero, improves on the recurrent ablation in terminal Brier and improves shifted sequence success by at least one point over filter and direct GRU on both. Retain the result even if the task saturates. This screen cannot establish the net value of early access. Stop after the diagnostic.

## Additional checks specified after viewing results

The fixed four-mode push filter may be too restrictive. As a sensitivity check, integrate the original noisy packet likelihood and exact pulse equations over uniform grids. Use 41 and 81 midpoint bins per axis over the training range [0.80,1.12] kg × [0.14,0.23] and over that range expanded by half its width on each side. Report both priors and resolutions. This comparator uses privileged analytic physics. It is not part of the original decision rule.

On walking, reproduce all five embedding fits solely to inspect calibration of the selected action, failure before the last command, rank of the first successful plan and concentration of the selected sequences. Compare with the fixed action table, direct predictor and filter. Verify replay against the original metrics. Retain all original results. No tuning or policy replacement.

## Results · stop at development

[Generated tables, intervals and all settings](CONSEQUENCE_TABLES.md) · [Scores by fit](consequences.json) · [Post hoc results](consequence_diagnostic.json)

![Observed and predicted walking success and pushing comparison](consequences.png)

**The embedding rollout passed the planned pushing screen and failed on walking.** Its average error across candidate plans can fall while its first choice fails. This study measures performance with the full initial packet. It cannot establish when to pay for that packet.

### Where prediction and selection diverge

In shifted walking, mean Brier loss after two commands fell by 0.06070 versus the direct GRU (descriptive 95% interval −0.11147 to −0.00617). The terminal difference of −0.02786 had an interval spanning zero. Actual sequence success fell from 73.75% on familiar floors to 9.38% on the two shifted floors. The direct GRU achieved 17.81%, the filter 18.75% and the fixed training table 54.69% on the shifted floors. Ordered-sample ridge dropped from 82.81% to 40.62%, below last-sample ridge at 45.31% on the shifted floors. More input samples did not ensure better transfer.

**Post hoc walking diagnosis.** At the 0.035 s solver setting all 32 starts had a feasible plan. The embedding model assigned its selected plan 91.01% mean success probability, yet only 5 of 160 start-by-fit choices succeeded. These choices share 32 starts. Within a fit the most common plan accounted for 99.38% of choices on average. After two commands 19.38% of selected prefixes already had no successful suffix. Most failures therefore still had a possible last-command correction. At 0.080 s, 30/32 starts were feasible and 56.88% of selected prefixes were irrecoverable after two commands. The first successful plan ranked 13.95 on average among feasible starts there. The failure occurs at different stages. The experiment did not test a controller that observes and replans at each stage.

The walking input representation had a mean effective covariance rank of 1.22 out of 32 for the embedding rollout, compared with 1.15 for the direct GRU. These are entropy-based effective ranks from centered validation codes. Low rank and repeated choices are consistent with limited differentiation of starts. They do not identify its cause. Cycling all command labels changes predicted terminal probabilities by 0.284 on average, so the model still responds to the proposed actions.

### What the pushing result depends on

The embedding rollout reached 65.43% shifted success, compared with 55.32% for the original discrete filter, 58.96% for the direct GRU and 63.21% without the auxiliary loss. The gain over the filter was 10.11 points [6.03, 14.41]. The gains over the direct GRU and recurrent ablation were 6.47 [−0.92, 15.72] and 2.22 [−2.79, 7.52] points. The planned success check concerned point estimates. These intervals leave the contribution of the embedding loss to control uncertain. Although Brier loss improved, the chosen pair of commands left no possible correction in 9.59% of shifted pushing cases for the embedding rollout, versus zero for the discrete filter.

**Post hoc physics sensitivity.** Keeping the original training bounds and integrating over 81 × 81 possible parameter pairs increased shifted success to 83.74%. Expanding the bounds produced 88.77%. The 41 × 41 grids yielded 83.89% and 88.87%. The stronger comparison uses the exact simulator equations and an assumed uniform prior. The initial advantage over the four-mode model is sensitive to its restricted parameter support. We cannot claim a general advantage over Bayesian inference. Neither grid was used to retrain or select models.

### Scope and implementation

- [Data and physical references](consequence_data.py) · [Model](consequence_train.py) · [Aggregation](consequence_score.py) · [Controls](consequence_check.py) · [Sensitivity analysis](consequence_diagnostic.py)
- [Walking signals and errors](consequences.npz) · [Paired per-start metrics](consequence_metrics.npz). The 48 paired training resets contain 6,144 replayed branches. The 32 fresh development starts yield 8,192 branches over four settings. Each 20 ms approach sample contains three angular velocities and the joint-velocity norm. Training targets use the last 100 ms of each command, before the hold. Data are stored as float32 for sensors and float64 for terminal errors. The preflight replay took 8 s. Pushing uses 128 training and 512 validation noise draws, paired over modes, with common future noise at each stage. The shift covers four fixed parameter pairs. Noise repetitions do not give independent objects.
- All methods see the same allowed initial sensors apart from explicit input ablations. The direct GRU reads the sensor sequence and scores each padded action prefix with an MLP. The rollout predictor uses a GRU cell on a one-hot command and stage. Both embedding variants match the moving-average encoder of the future sensor window via cosine loss. Only the embedding variants receive the auxiliary signal. There is no decoder, pricing input or ground-truth observation during rollout. The recurrent ablation matches the embedding rollout's trainable parameters exactly (7,617 walking, 7,809 pushing). The direct networks have 8,641 and 9,121. The pulse encoder sees one packet. No all-method latency match was attempted. This comparison does not isolate a pure self-supervised learning effect.
- For each prefix the target is the maximum terminal success over all completions. A one-command forecast answers whether any two-command suffix could work. Sequence selection maximizes predicted terminal success without consulting the two earlier heads. Lost-prefix rates evaluate that selected sequence. The first two heads supply training supervision and diagnostics only. Brier scores average uniformly over prefixes at their own depth. All prefixes of a start remain together.
- The discrete filter uses equal prior weights, training-only class means and a Ledoit–Wolf pooled covariance on standardized walking traces, or known Gaussian pulse likelihoods. The fixed table uses the unconditional training mean for each plan. Paired percentile intervals resample complete starts and the five initialization indices separately, sharing weights across methods. They condition on the training data and chosen settings. No multiplicity-adjusted inference or independent reproduction is claimed.

### Next hypothesis for review

Test whether observing the first command's actual response can repair the **ranking of the remaining suffixes**. Compare recalculation by a filter, a direct recurrent policy and a rollout, with equal information and the same remaining commands. Keep the two failure stages separate. Estimate the additional achievable success before spending on any new training. The current result does not authorize a fresh confirmatory comparison.

## Reproduction

Run from the project root. Scoring uses Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0 and Matplotlib 3.10.8. Training and post hoc checks use PyTorch 2.8.0+cpu on CPU with one thread per process. For simulation use the same [walking dependencies](DEVELOPMENT.md) with MuJoCo 3.10.0 and ONNX Runtime 1.23.2. The archived metrics allow interval and table replay without retraining.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
out=$(mktemp -d)
python revision/consequence_check.py
python revision/consequence_score.py revision/consequence_metrics.npz > "$out/scores.json"
cmp "$out/scores.json" revision/consequences.json
python revision/consequence_report.py "$out"
cmp "$out/CONSEQUENCE_TABLES.md" revision/CONSEQUENCE_TABLES.md

# Optional independent sensor-window checks and walking bank regeneration
PYTHONPATH="$BAM:${PYTHONPATH:-}" python revision/consequence_check.py "$RL" "$WALK"
bash revision/consequence_run.sh "$out/branches.npz"
python - "$out/branches.npz" <<'PY'
import numpy as np
import sys
a,b=np.load(sys.argv[1]),np.load('revision/consequences.npz')
assert set(a.files)==set(b.files) and all(np.array_equal(a[k],b[k]) for k in b.files)
PY

# Fit from the archived walking bank and deterministically generated pulse data
bash revision/consequence_fit.sh "$out/fits"
python revision/consequence_score.py "$out/fits" "$out/metrics.npz" > "$out/refit.json"
cmp "$out/refit.json" revision/consequences.json
python revision/consequence_diagnostic.py > "$out/extra.json"
cmp "$out/extra.json" revision/consequence_diagnostic.json
```

All training traces at stored precision and terminal errors matched the preceding banks. Independent open-loop replay of 40 branches on three IDs matched the initial and subsequent sensor windows. All 343 pushing sequences were checked across all eight validation parameters. Perfect labels and a probability of 0.5 passed the metric controls. Aggregate scores replayed byte for byte. All direct and embedding-rollout walking fits and all four models at the first push initialization reproduced their per-start metrics exactly during internal checks.
