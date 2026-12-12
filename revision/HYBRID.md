# Can a learned correction tell when another pulse is worth its cost?

**Phase 3 exploratory simulation, 12 December 2026.** The user approved developing the differentiable physics hybrid. This document specifies the pilot before data generation. A1 remains unchanged. This pilot does not use a confirmatory split.

## Plan and decision

1. Recheck the post hoc [pushing decomposition](BRANCHES.md) with 512 fresh sensor draws on the four previously inspected shifted settings. Keep the 81 × 81 grid, price, hidden-packet comparison and inherited first commands computed from the fresh approach. This checks noise sensitivity on known objects.
2. Introduce a controlled discrepancy, linear drag during sliding. Compare nominal Coulomb physics, a scalar drag coefficient fitted by least squares, differentiable physics with a neural residual, the same residual with a JEPA-style predictive embedding loss and a privileged exact-law comparator.
3. Before any extra action, predict the expected success of replanning with the prospective packet. Evaluate selective probing against always, never and withholding the packet at identical movement. Compare models under both parameter and law shifts. Check numerical sensitivity.
4. Proceed to a walking implementation only if the hybrid warrants it. On both exterior cohorts with positive drag require at least one net point advantage and positive lower descriptive limits against the nominal, scalar and no-embedding alternatives, and both fixed policies under the hybrid's own planner. Require a positive lower bound for using the packet on selected actions and the same direction of the hybrid versus no-embedding difference across numerical controls. Otherwise stop and report. This is a feasibility criterion for development.

## Dynamics and splits

The analytic pushing task keeps the original eight pulses, stationary start in two-second slots, 13 cm goal, 4.5 cm tolerance and 0.05 intervention charge. Apply command 1, then the first action proposed from its noisy response by each previous frozen JEPA-style predictor, then choose whether to insert command 7. Both arms have two ordinary commands remaining. The extra pulse changes displacement and adds two seconds. Keep all seven possible ordinary commands. Every method shares the committed first action and noise per fit.

During motion the magnitude of acceleration is signed along the force axis. Integrate dv/dt = |F|/m − μg − βv from rest during the pulse, with static sticking when the drive term is nonpositive. Then set force to zero and stop at zero speed. Use the signed displacement, mean drive acceleration and mean coasting acceleration with the archived additive Gaussian noise. This is a synthetic discrepancy with a known solution. No claim about a real material.

Train using noise-free simulator packets from all eight commands at the 36 centers of a 6 × 6 mass/friction grid over the original bounds [0.80, 1.12] kg × [0.14, 0.23], with β = 0.8 per second. Training inputs include the physical calibration settings. At deployment neither the hidden setting nor true drag is given to the learned predictors. All use the same uniform prior inside these bounds. The scalar fit knows the missing equation family. The privileged comparator knows the current β. Both have the same finite grid.

Draw 32 new interior pairs uniformly, and 32 exterior pairs uniformly from the box enlarged by half each range on each side, rejecting interior points. Use 16 independent noise draws per pair. Pair innovations across drag conditions. Report interior at 0.8, exterior at 0.8, exterior at 1.6, and a return to zero drag on the exterior pairs. No tuning on these outcomes. The last three conditions share physical pairs. Compare using 5,000 crossed percentile resamples of complete physical pairs and five fit indices. Keep all draws for a pair together. The replication instead resamples noise indices and fits conditional on its four settings.

## Hybrid and planning controls

The network receives nominal pulse features, command and hypothesized mass and friction. Predict corrections to effective drive, coast and displacement through a differentiable positive-scale layer, preserving sign and sticking. Minimize standardized packet squared error. The embedding variant also predicts the encoding of the realized packet from a representation of the nominal packet and the action-conditioned transition. Use a shared width-32 packet encoder with an exponential-moving-average target, decay 0.99, cosine loss weight 0.25, 300 full-batch AdamW steps at 0.003. Use five matched initializations and no checkpoint selection. Fit the scalar control over [0,3] per second. Deploy each fitted dynamics model without adaptation on new outcomes.

Use a 21 × 21 midpoint grid for the prospective experiment. Compute posterior weights after the two ordinary packets. For the probe branch, integrate over potential observations by 64 shared scrambled Sobol draws from the predictive mixture. Maximize expected success separately after each hypothetical observation. Charge the price once. Break ties toward no pulse and use a stable suffix order. Only after commitment use the realized extra packet to select the two remaining commands. Evaluate also the blind continuation conditioned on the motion but without the extra likelihood. Record relative value predictions and actual paired payoffs. Repeat at 41 × 41 and 128 draws, separately and jointly, on the first eight pairs and first four noise draws per cohort. These numerical checks have limited sample size.

Utility is binary success minus charge. Compare selective utility with always and never under the same controller. Also evaluate all selectors on the same privileged exact-model continuation decisions to isolate the purchase choice from suffix quality. The published intervals are descriptive. No power or material validation is implied.

## Post hoc diagnostic specified after viewing the original results

On exterior settings at training drag, even the known-law filter often skips a useful pulse. The original grid excludes every true exterior pair. Diagnose prior support at fixed resolution by retaining the exact 21 × 21 hypothesis grid and appending 11 rows on each side per dimension. Use 43 × 43 uniformly weighted hypotheses with unchanged spacing and the original 64 draws. Repeat all cohorts, fits and models without tuning or changing the original results. Reconstruct learned laws at the identical seeds and verify the original table before extending it. Report paired changes including any losses for the interior cohort. This comparison changes the inference prior only. It is not a new primary or a release condition.

## Post hoc attribution of the grid effect

After inspecting both grids, cross the narrow and wide yes/no decisions with each grid's two fixed continuation policies, for the same fit, noise and committed action. Report all four cells and the average of both switch orders to partition the net change. The two paths need not agree. Use the same paired intervals. This is a retrospective decomposition, not an additional trained method.

## Development outcome · stop before walking

[Generated comparisons and intervals](HYBRID_TABLES.md) · [Initial estimates and numerical controls](hybrid.json) · [Extended range](hybrid_wide.json) · [Crossed policies](hybrid_cross.json)

The fixed pulse paid for itself under known physics on the four reused settings. Masking the measurement while preserving the motion reverses the sign of the gain. This replication varies noise only. It supports the value of observing that pulse in those settings. It cannot establish when to buy it.

The planned hybrid screen failed. The extra embedding loss changes utility by +0.06 points at calibrated drag and −0.09 at double drag on the exterior pairs. Both descriptive intervals include zero. The sign also changes with numerical settings on the calibrated subset. Always probing beats the hybrid by 20.46 and 10.94 points respectively. Even the exact dynamics model assigns zero prior probability to every actual exterior pair. Accurate pulse predictions conditional on a hypothesis do not guarantee useful inference about the object.

The learned component predicts a single pulse response with an auxiliary embedding loss. A Bayesian planner integrates prospective observations and chooses commands. The first proposed command is shared across methods. The ablation therefore measures the incremental benefit of the embedding loss in the response model only.

### What changed after widening the grid?

![Net utility and attribution for the calibrated exterior cohort](hybrid.png)

With the same fits and a wider range, the hybrid rises from 59.22 to 94.66 net points per 100 starts at calibrated drag. A fitted scalar reaches 95.59. The extension also increases the number of hypotheses from 441 to 1,849 and changes their weights. The comparison cannot isolate coverage from computational budget. The hybrid loses utility on the interior cohort and still trails always probing at double drag.

Let U(i,j) use grid i for the pulse choice and grid j for the two subsequent commands. N and W denote narrow and wide. The decision share is half the sum of U(W,N) − U(N,N) and U(W,W) − U(N,W). The continuation share is the remainder. For the hybrid at calibrated exterior settings the two shares are +5.26 and +30.18 points. The interaction is −3.63 points, so attribution depends on switch order. This equal split of the interaction is a reporting convention. Neither share measures the incremental contribution of JEPA.

### Scope of the candidate contribution

Marina Y. Aoyama, Joao Moura, Juan Del Aguila Ferrandis and Sethu Vijayakumar (2025), [Poke and Strike: Learning Task-Informed Exploration Policies](https://proceedings.mlr.press/v305/aoyama25a.html), already study when to stop physical exploration before acting. Weizhi Nie, Weichao Liu, Honglin Guo and Yuting Su (2026), [Phys-JEPA: Physics-Informed Latent World Models for Multivariate Time-Series Forecasting](https://arxiv.org/abs/2606.16076), already combine physical and residual latent components for forecasting. Neither general idea is a priority claim here.

The candidate contribution is an audit of where decision utility comes from. Mask observations at matched motion, then separately exchange the rule for buying a measurement and the rule for acting afterward. A gain attributed to timing should persist when the continuation policy is fixed. Priority and external validity remain open. For review, compare prior ranges with equal hypothesis counts and compute budgets on fresh physical families, then seek independent replication in walking if warranted. No new test, primary or protocol freeze.

## Reproduction from repository root

Local CPU run with Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, PyTorch 2.8.0+cpu, scikit-learn 1.8.0 and Matplotlib 3.10.8. Use the existing development environment. The full refit took about 75 seconds with five workers here. A second local run matched the archived arrays and summaries. This is a repeatability check within one environment.

```bash
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
out=$(mktemp -d)
python revision/hybrid_check.py
python revision/hybrid_score.py revision/hybrid.npz > "$out/hybrid.json"
python revision/hybrid_support.py report revision/hybrid.npz revision/hybrid_wide.npz > "$out/hybrid_wide.json"
python revision/hybrid_cross.py revision/hybrid.npz revision/hybrid_wide.npz > "$out/hybrid_cross.json"
python revision/hybrid_report.py "$out"
for name in hybrid.json hybrid_wide.json hybrid_cross.json HYBRID_TABLES.md hybrid.png
do
    cmp "$out/$name" "revision/$name"
done
# Optional full reconstruction including the earlier first-command models
bash revision/hybrid_run.sh "$out/refit"
```

The check compares 144 motions against independent integration and verifies derivatives, splits, action pairing, 336,000 terminal branch entries and independence of the decision from the future packet. Exact figure bytes may depend on rendering libraries.
