# Would the robot still make the movement without its measurement?

**13 December 2026 · Phase 3 · exploratory development.** Plan recorded before collecting these branches. The user approved the pivot to decision-relevant uncertainty. [A1](A1.md) remains the historical draft primary. No new confirmatory comparison or test is authorized here.

## Question and contrast

Can a learned world model predict when permission to use a future observation makes an otherwise unjustified physical movement worth buying? Give each controller the same history twice, with permission denied or granted in advance. It must choose immediate continuation, a positive probe or its negative counterpart. The new reading cannot enter the purchase decision. Masking holds the motion and the low-level controller fixed. We intervene only on information available to the high-level planner. Count ties with immediate continuation as a refusal. Retain the five-point price, both tasks, prior objectives and every failure. Fit and validation here are development only.

At a fixed context and hidden-world pair, let D be best direct success, B the highest best blind success across movements and F the highest sensor-contingent success across movements, before price. An information-dependent purchase requires B − D ≤ 0.05 < F − D. Report the two endpoints, not just success. Distinguish this switch from changing direction, a movement that pays even blind, and one that never pays. For each probe separate the existence of conflicting successful continuations from the capacity to observe the distinction. Report the paired-world ceiling and the deployable predictions separately.

## New paired banks

Start with two ordinary commands. Only then change the dynamics, before applying any further command. The new hidden index is equally likely and cannot affect the shared history. Surface conditions remain constant after that change. A public family index identifies the type of candidate pair, never its hidden member or validation parameter. Within each family compare the anchor with one alternative. Share resets or physical pairs across families. First evaluate the original positive-only menu and then both signs. The latter is the focal diagnostic. Use the same two ordinary continuation commands after every option.

- Walk. 32 fitting and 32 fresh validation resets in [the inventory](SEEDS.md). Approach on 0.020 s floor for 25 ticks, then cycle the four amendment 10 first commands by reset position modulo four for 20 ticks. Future floor solver constants in seconds are 0.020 versus 0.065 or 0.050 on fit, and 0.020 versus 0.080 or 0.035 on validation respectively. Preserve all policy, delay and actuator history. Optional yaw command +1 or −1 rad/s for five ticks. Record the four sensor channels. Enumerate the same four commands for 30 ticks twice and hold 25 ticks. Keep the 15 cm forward, 4 cm lateral and 25 degree target, maximum 1 cm and 10 degree errors throughout the last ten samples and upright threshold 0.5. This is a simulator intervention on contact response.
- Push. Sample 512 fit and 256 validation mass/friction pairs uniformly in [0.64,1.28] × [0.095,0.275]. Use linear drag 0.8 for command 1 then cycle commands 0–3 by pair index modulo four. Share independent ordinary Gaussian packet noise with the original scales. After that fork compare the same law with either reduced reverse actuation (factor 0.65 fit, 0.50 validation) or quadratic drag (coefficient 2.4 fit, 3.2 validation). Use the two signs of the original 7.5 N, 75 ms probe and the 28 unordered ordinary pairs in two-second slots. Keep 13 cm goal and 4.5 cm tolerance. No first-action proposal search.

## Observation and model

Use one binary high-level measurement per optional motion. Separately for each family and sign, fit a standardized nearest-centroid discriminant from the fit bank, with the pooled fit channel deviations floored at 1e-8. Positive projection relative to the midpoint means alternative. Push uses the three response means for fitting and integrates the projected independent Gaussian noise analytically, with a constant zero bit for a null direction. Walk uses the actual deterministic five-tick window. All models see the same bit. No claim about unlimited sensor access. Conditioned on the paired context, enumerate both worlds and both bit outcomes exactly. The privileged comparator knows the pair of response distributions and both terminal success masks, never the active index before acting. Also give a distinct upper bound allowing perfect index revelation after motion.

Train a conditional model for the joint distribution of the next bit and each candidate's terminal success given ordinary history, family and first command. Forecast bit probabilities and continuation success conditional on each possible bit. Marginalize that same joint forecast when blind. Learn with expected binary cross entropy, integrating bit probabilities. Use five paired initializations, width 32, AdamW at 0.003, 300 full-batch updates, no selection. Compare an action-conditioned recurrent latent rollout against a direct network, with the same inputs, outcomes, bit labels and solver. Also compare training-frequency planning by family and first command, a local empirical Bayesian model using the eight nearest standardized histories with the same first command, and on pushing an analytical Bayesian filter with 512 mass/friction hypotheses and the fit laws. The latter knows the equations. No controller receives validation coefficients, reset IDs or true mass/friction. All have access to the same candidate menu. Report the robust immediate plan maximizing predicted average success, both forced choices, and blind optimization. Measure timing separately by exchanging the purchase rule with the empirical Bayesian model while fixing continuations. No separate JEPA claim in this pivot.

## Development decision

Focal contrast is paired net success of recurrent planning versus local empirical Bayes on both tasks, averaging families equally within each start. Compare against direct prediction, frequency planning, fixed interventions and the analytical baseline where available. Require a gain of at least one point with positive lower descriptive limit over every baseline, including when exchanging only the rule against local Bayes, on both tasks. Require at least 10% privileged information-dependent purchases and 10% refusals in each task, and positive lower limits for selected sensor use. Report detection and calibration errors for the privileged switch as diagnostics. A learned model sees less than the privileged pair. It may legitimately value measuring other unknowns. Keep 5,000 crossed paired bootstrap samples of validation starts and five fit indices, conditional on training bank and selected families. No tuning or replacement of a failed endpoint. Stop for review after both development tasks. No hardware evidence, manuscript rewrite, external registration, test allocation or freeze.

## Development results · stop for review

[Plan before collection](https://github.com/CLMNTGQ/probe-or-step/commit/8455d82668083c8ea3221dacf3843e054d7fefa9) · [Generated tables](FORK_TABLES.md) · [Context ledger](fork_contexts.csv) · [Full scores](fork.json)

**The learned planner failed both comparisons. Even perfect identification after the movement cannot reach the required 10% rate of information-dependent purchases on either validation bank.** This is a finite design limitation. It leaves the broader question of learned exploration open.

![Observed and perfect switch rates, followed by paired net differences against local Bayes](fork.png)

### Two pivots can be equally informative and have different value

In the [worked example](FORK_TABLES.md#worked-example-from-the-validation-bank), the 20 ms and 80 ms floors are equally likely. The robot has already taken two ordinary actions. Continuing immediately succeeds on the 20 ms floor alone. Both optional pivots produce a bit that perfectly distinguishes the two floors for this start.

- After positive yaw, no remaining command pair reaches the target on the 80 ms floor. Knowing the floor leaves optimal success at 0.50. The net score falls to 0.45.
- After negative yaw, suffixes 9–11 work on the 20 ms floor and suffixes 0–2 on the 80 ms floor. A single blind choice still gives 0.50. The bit allows a different choice on each floor, raising success to 1 and net score to 0.95.

This example was selected after scoring. It is the only walking switch in the signed validation bank. It illustrates the privileged planner's choice. The learned rollout did not make this switch.

### How many opportunities exist?

The positive-only control gave zero privileged switches in either task. With both signs, 21 of 64 walking contexts justify an extra movement even blind, one requires the bit, and 42 refuse. For pushing the counts are 11, 37 and 464 of 512. The 37 switches all occur under reduced reverse actuation, where the positive pulse has identical responses under both laws. A negative pulse makes the difference observable. Quadratic drag yields zero switches. These are counts of paired contexts. Independent units are 32 walking resets and 256 objects, each used in two families.

The perfect-reading reference in the design allows the high-level planner to learn the hidden member **after** committing to the movement. We also counted which of those purchases would disappear if the measurement were withheld. This diagnostic separates all purchases from purchases caused by information. Perfect reading leads to 24 and 52 purchases in total, including the 21 and 11 already justified blind. At most **3/64 (4.69%)** and **41/512 (8.01%)** therefore qualify. The 10% criterion would require 7 and 52. This bound applies to the specified paired planner and validation banks. It places no such limit on a controller also uncertain about the object or reset.

### Why the bound holds

The following derivation is an interpretation and audit of the design. It uses two equally probable worlds, deterministic binary suffix outcomes and the same finite menu in each world. Let $S_w(a)$ be the set of successful continuations in world $w$ after action $a$. Write $C_a$ for the event that both sets are nonempty and disjoint. Let $T_a$ be the total variation distance between their two measurement laws, conditional on the paired context. For a fixed extra movement with blind value $B_a$ and observed value $F_a$,

$$
F_a-B_a = \tfrac12\, \mathbf{1}_{C_a} T_a.
$$

If the sets intersect, one continuation succeeds in both worlds. If either is empty, the observation cannot create a successful continuation. In the remaining case a blind plan wins half the time. For each bit $z$, select a successful suffix for the more likely world. The resulting success is $\tfrac12\sum_z\max\{p_0(z),p_1(z)\}=(1+T_a)/2$. This gives the identity, including ties.

Let $B$ and $F$ maximize the respective values over extra movements. For a price $0<c<1/2$, the switch $B-D\le c<F-D$ occurs exactly when all three conditions hold.

1. Direct success $D=1/2$. If direct always works, no gain is available. If it never works, any feasible extra movement already wins blind at this price.
2. No extra movement admits a common successful suffix. Such a movement would already win blind.
3. At least one movement has conflicting suffixes and $T_a>2c$. Here the required separation is strictly above 0.10.

Under perfect revelation the third condition reduces to the existence of a conflict. The resulting ceiling is constant for all prices strictly between zero and half a success in this paired binary setting. The observed switch rate can still vary with price. The identity and the switch criterion were checked against explicit enumeration of all bit-contingent suffix pairs. This argument makes no priority claim.

### Which part of planning failed?

All values below use the signed menu. Each difference is in net points per 100, with paired descriptive 95% intervals. The results preserve all starts and all five initializations.

- **Entire policy.** Latent rollout scored 62.50 against 65.00 for local Bayes on walking, a difference of −2.50 [−8.94, +4.17]. Pushing scored 72.27 against 74.38, a difference of −2.11 [−6.54, +2.13]. Both intervals include zero. On walking the eight nearest histories exhaust all eight training starts per first command. Local Bayes therefore coincides with the frequency baseline. These two rows represent one effective comparator.
- **Movement decision alone.** Keeping the local Bayesian continuations and changing only the choice among immediate, positive and negative gave −0.16 [−6.03, +6.38] on walking and −5.31 [−8.09, −2.59] on pushing. This isolates the movement rule conditional on that particular reader. It includes choice of sign. The result on pushing argues against transferring the learned decision rule to that reader.
- **Using the observation at the chosen movement.** The rollout gained +0.16 [−0.62, +1.25] on walking and +0.30 [−0.23, +0.84] on pushing, averaging over all starts. It bought in 28.12% and 47.73% of cases. Sensor permission induced purchases in 0% and 1.37%. On pushing it recalled 8.11% of privileged switches, with precision 42.86%. These rates diagnose a discrepancy with a more informed planner. The extra measurement can also resolve uncertainty about the starting state.
- **Analytical pushing reference.** Knowing the form of the training equations, this controller scored 85.20, compared with 72.27 for rollout. Access gained +2.00 [+0.95, +3.08] over its own optimized blind policy. At the same chosen movement, using the bit gained +2.25 [+1.37, +3.20]. The former contrast was +4.41 for reduced reverse actuation and −0.41 for quadratic drag. The controller used the fit coefficients and had no access to the true validation parameters.

### Scope and implementation

The fresh bank contains 64 MuJoCo starts × three floor responses × three movement options × 16 suffixes, or 9,216 walking branches. The 768 simulated objects give 193,536 terminal combinations across three laws, three options and 28 suffixes. The two families share the anchor. Training and validation have disjoint starts. Histories use all 45 walking ticks (three gyro channels and a joint-speed norm), or two noisy three-channel pushing packets. A decoder fitted on training data alone compresses the extra response into a bit. The bit is deterministic on each simulated walking branch. Its Gaussian probability is integrated for pushing. The fee is hypothetical. The extra movements add 0.10 s or 2 s.

For each family and motion, the networks predict the bit probability and a success logit for each suffix conditional on each possible bit. Their product gives joint mass for a bit and success. The solver sums over bits before maximizing for blind decisions, and maximizes separately for each bit before summing for informed decisions. It favors the earliest index within $10^{-12}$, with immediate first. The rollout shares a latent transition between a movement and an observation update. The two-command suffix is scored by a vector output. The direct network predicts all entries at once. Both use identical targets and optimizer schedules but have different parameter counts. No auxiliary JEPA loss is present.

The ledger uses zero-based validation rows and actions 0 (immediate), 1 (positive), 2 (negative). The endpoint columns are pre-price probabilities. The generated tables report errors on these endpoints and bias of the switch frequency. The deterministic switch rule emits no calibrated event probability. Crossed bootstrap draws resample starts and initialization indices independently, keeping comparisons and families paired. They condition on the fitting bank, decoder and two selected families, with no multiplicity correction. None of the numerical comparisons constitutes a confirmatory test.

**Decision for review.** Retain this failed screen. Before further neural fitting, check that the task permits a meaningful fraction of cases where the recovery action depends on the hidden dynamics and is still physically possible. Any new tasks, family mixture or objective require a separate prospective design. A1, the manuscript, unused test seeds and the repository visibility are unchanged.

## Reproduction from the repository root

[Raw walking bank](fork_walk.npz) · [Walking forecasts](fork_walk_values.npz) · [Pushing forecasts](fork_push_values.npz) · [Data](fork_data.py) · [Model](fork_fit.py) · [Scoring](fork_score.py) · [Checks](fork_check.py) · [Reporting](fork_report.py)

Use the [consequence study environment](CONSEQUENCES.md) and [pinned simulation assets](../research/microduck-sim/README.md#robot-pairing-and-task). The analysis uses Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0, Matplotlib 3.10.8 and PyTorch 2.8.0+cpu. Simulation adds MuJoCo 3.10.0, ONNX Runtime 1.23.2, colorama 0.4.6 and the pinned RL, BAM and WALK paths. All modes require a new destination. Exact PNG comparison depends on rendering libraries.

```sh
out=$(mktemp -d)
bash revision/fork_verify.sh "$out/archive"
bash revision/fork_verify.sh "$out/refit" --refit
# Optional full recollection with RL, BAM and WALK exported
bash revision/fork_verify.sh "$out/simulation" --simulate
```

All 20 fits were repeated on the same banks. Both forecast archives matched byte for byte. Archive scoring reproduced the JSON, ledger, tables and figure. [Uninterrupted replay](fork_replay.py) of 36 branches on the first and last reset matched the shared histories and sensor traces exactly and terminal errors to absolute tolerance $10^{-14}$. Independent numerical integration computed 864 pulse responses, including frictional arrest, and verified the probe signals and suffix masks on 32 sampled objects. The checks are internal. No hardware experiments or independent replication were performed.
