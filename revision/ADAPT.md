# Can the model tell when its predictions need correction?

**13 December 2026 · Phase 3 · exploratory simulation.** Development plan recorded before generating these outcomes. This extends [the hybrid pilot](HYBRID.md). A1, the manuscript and all prior studies remain unchanged.

## Decision and falsification

An adaptive controller should predict the consequences of new measurements, use them to update its state and improve net utility under dynamics absent from calibration. The focal development contrast is adaptive JEPA-style prediction versus adaptive analytical Bayes on an equal-weight mixture of two unfamiliar laws. A higher score alone cannot identify better timing. Hold subsequent commands under a common controller when comparing the purchase rules. Separate detection, prediction, action selection and execution.

Retain the same pushing task, action IDs, 13 cm goal, 4.5 cm radius, two-second slots, noise and price 0.05. Start with command 1, then the ordinary command proposed by each frozen amendment 10 predictor on the first observation. After the second observation choose between continuing immediately and inserting command 7. Optimize two remaining ordinary commands jointly. The terminal utility is binary success minus the charge for the optional action. The measurement of command 7 remains hidden until the choice is made. Also evaluate keeping the motion and hiding its packet. No weights change during evaluation.

## Physical settings

Use 48 fresh mass and friction pairs uniformly sampled in the doubled box [0.64,1.28] kg × [0.095,0.275]. Share eight independent Gaussian noise sequences per pair, identical across laws, controllers and five paired initializations. The unit of physical replication is the pair. Every law stays stationary during an episode.

- Calibration check with linear drag β = 0.8 per second.
- Parameter shift with β = 2.4 per second, beyond training.
- New velocity law. Replace linear drag by opposing acceleration 2.4 v² in SI units.
- New directional law. With β = 0.8 reduce the magnitude of negative forces by 35 percent. Positive pulses and zero remain identical to calibration. This models directional actuation loss. It provides a negative control for observability.

Compare the last two laws separately and pooled. In the directional comparison isolate histories without a reverse command. Check identical observations, optional decisions and suffixes across matched worlds. For each such history compute whether a **single** plan succeeds under both laws for each branch. Bound the regret of an observer who knows the pair and the two candidate laws with equal probability but cannot tell them apart, relative to a law-aware oracle. Positive pulses alone cannot distinguish the two.

## Models and budget

Fit two versions of the same width-32 differentiable pulse model with a latent drag coordinate. Use 512 scrambled Sobol calibration points covering the full physical box and β from 0 to 1.6. Supply all eight noiseless response packets. Use the same five initializations and 300 full-batch AdamW steps at 0.003. Minimize standardized packet squared error, optionally adding 0.25 times cosine distance to an exponential-moving-average embedding of the realized packet (decay 0.99). As in amendment 13 the network predicts positive multiplicative corrections to drive, coast and displacement, conditional on a physical hypothesis and command. It does not get the actual evaluation parameters.

Each adaptive model represents a distribution over latent hypotheses. Begin with half the probability at calibration drag and half distributed uniformly over [0,1.6]. Update after each observation with the packet prediction error and known noise covariance. The posterior mass on the variable-drag component scores suspected mismatch. Evaluate discrimination against the stable case by pooled AUROC. It is a model-dependent score, not a probability that the true law is novel. Track posterior mean displacement error across the seven ordinary commands before and after the hypothetical measurement on all starts. This diagnostic uses counterfactual outcomes for scoring only.

Compare analytical Bayes, the learned response without the embedding loss and the JEPA-style response, each with fixed or adaptive drag. Fixed-drag filters still update mass and friction. Include fixed-drag analytical Bayes with the prior mass and friction box from amendment 13 to isolate range at equal count. All use the same scrambled 512 hypothesis locations in normalized mass and friction coordinates, 64 prospective draws, and the same 28 unordered suffixes. Use the same numerical likelihood, ties and action enumeration. Predict before buying. Buy only if expected success gain exceeds the price. All response tables are precomputed. Equal online planning counts do not equalize offline training or encode equal physical assumptions. On the first 12 pairs and four draws also use 1,024 hypotheses and 128 samples together. No tuning on outcomes.

## Evidence required before a walking extension

Use 5,000 paired crossed resamples of physical pairs and fits, preserving the pairing of laws and all within-pair draws. Intervals are descriptive 95 percent percentiles. Require at least one net point and a positive lower bound on both unfamiliar laws over adaptive analytical Bayes, the no-embedding model, the fixed-drag counterpart and the two constant pulse choices. Also require a positive lower bound for use of the optional sensor on selected actions and the purchase contrast with analytical continuations held fixed, and a positive gap against adaptive Bayes on both numerical subsets. Report all failures. For attribution also cross the two controllers in both orders as in amendment 13. Stop for review after development. No hardware, confirmatory evaluation, new primary or external registration.

## Development outcome · stop before walking

[Generated comparisons](ADAPT_TABLES.md) · [Decision archive](adapt.npz) · [Scored results](adapt.json) · [Post hoc replay](ADAPT_AUDIT.md)

![Adaptive JEPA against two adaptive comparators](adapt.png)

The planned screen failed. Across the two unfamiliar laws the model with the auxiliary embedding loss gains 1.45 utility points over adaptive analytical Bayes, with a descriptive interval of [0.25, 3.19]. Switching only the yes/no decision while keeping Bayesian continuations gives +0.78 [0.17, 1.59]. With the same learned model but fixed drag as comparator, the full gain is +4.16 [1.21, 8.22]. The adaptive model without the embedding loss comes within 0.23 points of the JEPA variant. The interval for their difference spans zero. These paired contrasts have different comparators and do not add up.

The latent variable being updated online is the belief over physical hypotheses. A learned model predicts conditional responses, and the same Bayesian planner integrates them in every arm. Thus the comparison with analytic responses does not establish an advantage over Bayesian inference itself. It also cannot distinguish a useful approximation from favorable numerical error. On the common numerical subset the quadratic contrast changes sign when the budget doubles. The five fits share the same 48 physical pairs. The results are conditional on this calibration bank, quadrature and these two laws.

### Did the controller recognize a mismatch?

The variable-drag posterior barely discriminates unfamiliar from stable episodes (pooled AUROC 0.523 for adaptive JEPA). A favorable value contrast does not establish reliable detection. In the quadratic case the optional observation lowers displacement RMSE from 22.6 to 16.2 mm and selective probing improves over both constant choices. In the directional case the same error rises slightly and the selective point estimate trails never probing by 2.14 points, with an interval spanning zero. Revealing the sensor on selected movements still contributes +5.52 points over masking it. That comparison holds the motion and charge fixed. It cannot by itself justify paying for that motion.

### Why indistinguishable histories matter

For 1,378 of 1,920 paired histories, the two commands before purchase never apply negative force. Conditional on the same mass and friction, each of these packets and the optional positive packet has the same distribution in the stable and directional worlds. With matched noise they are identical. Therefore any policy restricted to those observations must use the same distribution of continuations in both worlds. This is a property of the constructed intervention. Furthermore, the response models enforce sign symmetry, so none can represent weaker reverse actuation even after observing it.

Let U(l,a) be utility for law l and a complete remaining plan a, including whether to pay for the pulse. In the indistinguishable subset an observer granted mass and friction but denied the law can attain at most max over a of the two-law mean U(l,a). Randomization cannot improve on that maximum. With the law revealed, the corresponding value is the mean of the two law-specific maxima. Enumerating all plans gives a gap of only 0.181 points. A shared successful plan without probing exists in 99.64% of these histories. This upper bound on the value of the law applies **only with the physical pair given**, at equal law weights and with the current action menu.

The [post hoc replay](ADAPT_AUDIT.md) shows that the adaptive JEPA controller still loses 255 successes and recovers 12 across those matched histories. Its plans contain reverse actions in 862 cases. With no reverse in the continuation all outcomes match. These counts describe the same inputs across two worlds. They do not measure the effect of replacing the probe. The oracle result suggests checking for a plan that works across plausible worlds before collecting more data.

### Implementation and reproducibility

The filter uses equal prior weights over scrambled Sobol points. For hypothesis h, response mean f(h,a), Gaussian sensor scale σ and observed packet y, update the weight by multiplying by exp(−‖(y−f(h,a))/σ‖²/2) and normalizing. For the prospective pulse integrate the best continuation success over draws from this predictive mixture. The shift score is a diagnostic only. There is no separate tuned threshold or privileged evaluation label in the controller.

The calibration set uses the same mass and friction bounds as the wider inference prior. The analytical model has the linear equation. It can adapt the drag coefficient like the learned model but has no access to the unfamiliar laws. A larger posterior support count changes discretization as well as quadrature. The original acquisition price and all earlier outcomes remain intact.

Run from repository root with the [hybrid environment](HYBRID.md#reproduction-from-repository-root). The archive stores common random inputs, initial actions, terminal successes and continuation indices for all branches, pre-measurement forecasts, and adaptive diagnostics. The original run reused the verified first-command model cache. The reconstruction script refits those models and checks the earlier archived outputs.

```bash
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
out=$(mktemp -d)
cp revision/adapt.npz "$out/"
python revision/adapt_check.py "$out/adapt.npz"
python revision/adapt_score.py "$out/adapt.npz" > "$out/adapt.json"
python revision/adapt_report.py "$out"
python revision/adapt_audit.py "$out"
for name in adapt.json ADAPT_TABLES.md adapt.png adapt_audit.json ADAPT_AUDIT.md
do
    cmp "$out/$name" "revision/$name"
done
# Optional full CPU reconstruction, including the proposal networks
bash revision/adapt_run.sh "$out/refit"
```

The full serial CPU reconstruction took 6 min 53 s in this environment. It reproduced every archived array and the scored JSON exactly. All 384 ODE comparisons and 181,440 terminal branch checks passed. Exact figure bytes depend on rendering libraries. The checks include separate ODE integration, all terminal branch scores, matched histories, and a perturbation of the optional observation after predictions. This is an internal simulation check, with no independent reproduction or hardware validation.

## Proposal for review · When would another action be worth testing?

The current motion tests positive force. A robot about to reverse can have two independent problems. Its models may predict incompatible reverse trajectories, and its available test may fail to distinguish them. Or a common continuation may already work across the plausible responses. The next development question is whether a controller can tell these cases apart **without** oracle access to mass or friction.

For a fixed history let θ denote a candidate world with posterior weights. Let R(a,θ,s) be terminal success after optional motion a and suffix s, with the sensor ignored. Include the option of no extra movement, denoted by 0. Define

- B(a) = max over s of E[R(a,θ,s)], the best blind continuation after that motion.
- P(a) = E[max over s of R(a,θ,s)], the corresponding perfect-information ceiling.
- F(a) = E over the prospective packet y of max over s of E[R(a,θ,s) given y].

For an internally consistent predictive distribution, B(a) ≤ F(a) ≤ P(a). Ignoring y attains the lower bound. Giving the controller θ cannot reduce the upper value. Thus the predicted net gain splits exactly into

    F(a) − B(0) − cost(a) = [B(a) − B(0) − cost(a)] + [F(a) − B(a)].

If P(a) − B(0) cannot cover the price, even perfect identification would not justify that motion. If plausible worlds share one optimal suffix, P(a) = B(a). If the packet distribution is identical across those worlds, F(a) = B(a), even if optimal suffixes differ. These statements concern the assumed world distribution. A misspecified model can be confidently wrong. Finite prospective sampling can also violate the inequalities numerically. This algebra is a decision aid, with no claim of mathematical priority.

A follow-up could allow a matched negative pulse alongside the positive one for **all** methods. Include a shared-plan controller, a directional analytical filter and the learned model with an action-sign input. First compare them with the current motion menu, then expose the larger menu as a separate intervention. Match the cost, hypothesis count, observations and planning work. Preserve both the never-probe and forced-pulse controls. Evaluate whether the estimated ceiling predicts when a paid measurement is wasted, and whether the chosen direction changes the ranking of feasible continuations. A shared plan that wins without probing would be evidence against spending extra motion here. This is a proposal only. No new outcomes or seeds were generated for it.
