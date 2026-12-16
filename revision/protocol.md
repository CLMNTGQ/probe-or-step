**Current development direction** · [Timing and correctability](WORLD_MODEL_PROPOSAL.md). This branch records exploratory work only.

**Current proposal** · [A1 measurement purchase, development results and limitations](A1.md). The movement endpoint below is archived. No freeze.

# A + B | Prospective protocol for simulation only

**12 December 2026 · Draft before development calculations. No freeze.** The user selected A as primary and B as secondary. Preserve this initial specification and append development findings. All pilot work is exploratory. No held-out run or article change. See [seed exclusions](SEEDS.md).

## Development design

Study two consecutive decisions. On MicroDuck use only the archived training resets, 0–31 for design and 32–63 for validation, with the original direct and pivot branches, three continuations and sustained pose success without falling. On sliding use the existing finite pulse physics, commands 1 and 7 then one of 0–6, mass 0.80 and friction 0.14 or 0.23, Gaussian observation noise SIGMA and final distance tolerance 0.045 m. Draw 512 design and 512 validation contexts with independent noise. Development randomness uses NumPy SeedSequence [20261212,3,0,stream]. No test allocation.

For each task evaluate native signals and a separately declared intermittent channel that erases 60% of ordinary packets and 10% of pivot or pulse packets independently of support. This models unequal access to observations, an imposed intervention whose physical prevalence is unknown. Missing means unchanged prior. Compare both channels and never pool them. Use equal support weights for gates. Decode received signals by nearest standardized class centroid fitted on design only. Use log features on walking and the three original sensor coordinates on pushing. No final pose, simulator ID or reward is given before continuation.

Screen all walking design.json targets and tolerances and pushing goals 0.01 to 0.60 m in 0.01 increments. Choose by mechanics alone, maximizing the smaller of the two branch oracle gains, then their sum, then closeness of both best constant success rates to 0.5, then first in listed order. Keep the original walking primary as diagnostic. No learned method enters selection. Validate once on the separate development slice.

Require ordinary balanced decoding below 75%, disjoint optimal continuation sets between supports on each branch, at least 0.10 success gain from support knowledge over the best constant at the same fork, and both best constant success rates in [0.20,0.80]. Oracle uses support-specific population means, never per-reset hindsight. Check also oracle gain over an ordinary observation policy, and whether optimal expected probe minus direct success exceeds cost at 0.01 and falls below cost at 0.40. These proposals leave half the gap from chance to perfect decoding, a practically visible ten successes per hundred and room for both losses and gains. Values estimated on small banks are screens only. Failure blocks freeze. No retrospective target replacement.

## A | One primary comparison

At each independent start draw the known soft or higher friction prior uniformly on [0.1,0.9], sample the hidden support accordingly and draw cost uniformly on [0,0.4]. Reward is success minus cost for a probe. For each fitted seed estimate the branch and support success matrix and binary decoder confusion probabilities on development. Forecast the maximum posterior expected continuation success averaged over packets including missing, less branch cost. Blind forecast marginalizes the probe packet only. Break ties toward direct then lowest continuation index.

X is one if the full forecast chooses probe and the blind forecast chooses direct on the nearest belief grid with four intervals. S is one if X also holds at 16 and 64 intervals, with linear interpolation at four intervals and exact enumeration. Use the same histories, model and likelihoods throughout. Force probe at every start. Y is realized success with packet retained minus success with it erased, using exact posterior readout and paired physics in both cases. Cost cancels. Also replay direct retention and erasure descriptively. Population includes non-switches. A single binary switch is the count for a single opportunity.

Fit development-only cell means for X and for (X,S) on separate calibration starts, falling back to the parent mean for unseen cells and the grand mean for unseen X. Both predictors receive the same computation budget. Score d = (Y − prediction_X)² − (Y − prediction_XS)². One conjunction test requires positive mean d on **both** tasks with one-sided 95% lower bounds above zero. A useful gain is 0.0025 squared success units on each task, the variance explained by a five-point RMS difference in calibrated conditional means. Report whether estimates attain it. No alternate primary if switches are absent. A negative task estimate challenges generality and an imprecise result leaves it unresolved.

## Planning precision

Cross independent training seeds with shared independent starts. Use the square root of the sum of seed-mean variance divided by K and start-mean variance divided by N, with one-sided t critical value at min(K,N) − 1. This counts interaction variance twice. Pilot with independently bootstrapped fits on design and shared validation resets. Simulate centered paired differences under zero and the useful shift, resampling both axes jointly within each task. Seek at least 90% marginal power each for at least 80% joint by the union bound. Scan K = 8,16,32 and N = 128,256,512,1024,2048,4096. Treat empty stability strata or zero variance as unidentified. Recheck calibration and feasibility before freeze. A shifted pilot estimates precision conditional on its variance, never the probability that the effect exists.

## B | Secondary only

Compare selection by error in predicted changes of continuation values under packet erasure versus error predicting a shared frozen teacher representation. Evaluate the difference in selective policy net reward on unseen paired starts. Use independent model pools per training seed. No selection from test performance. Insufficient comparable candidates leaves B unresolved. Apply Holm across the two task-specific B tests. Report all other contrasts descriptively.

## Exploratory amendment 1, before new MuJoCo simulations

The original 32 design cells all gave zero direct oracle gain. Preserve that failure. A separate development assay tests whether a finer velocity menu can make the support matter. Keep turn25, both first movements, duration, supports and pose definition. Cross forward commands 0.21, 0.23, 0.25, 0.27 m/s with yaw 0.55, 0.65, 0.75, 0.85 rad/s. Compare position tolerances 1, 1.5, 2, 3 and 4 cm crossed with heading tolerances 5 and 10 degrees. Centimetre-scale variation is motivated by the original design bank's roughly centimetre-scale displacement between supports. Apply the same mechanical ranking and gates to the complete menu. No command removal. Do not select by planner switches or policy performance.

New development-only reset IDs 2026121200–2026121263, first 32 for design, last 32 for validation. Use streams 14–15 for calibration and validation and 24–25 for precision. No change to pushing. No test seed. Do not expand the search further on these validation data.

## Candidate execution contract for review

This section specifies future work. None of the following neural comparisons has run. The two-decision assay isolates the attribution question. It does not establish long-horizon transfer, natural packet loss, or a hardware effect.

### Data and budgets

After a successful design check, separate fitting, calibration, model selection and evaluation by reset. Plan 1,024 fitting, 512 calibration and 512 selection starts per task, shared across methods. In training only, use the same complete action forks, physical outcomes, packet masks and support labels for all methods. In deployment provide only the prior, cost, goal, command history and received packet or missing symbol. The analytic A planner reads the same standardized binary decoder as all other policies. Retain the continuous packet for the raw decoding audit only. Fit the decoder and likelihoods only on fitting starts. Use balanced support pairs in fitting. Draw prior, support and cost as specified above for all evaluation and calibration. No learning or normalizer changes at test. Blind forecasting never sees the realized packet. Erasure precedes decoding and all memory updates. In all interventions restore identical simulator and RNG state. A fall is a failure under either arm. A missing simulation record invalidates the run and triggers a logged investigation, never case deletion.

Use at least eight independent training seeds per task with the same seed index across methods. For A each training seed draws an independent bootstrap of the fixed fit bank and recalibrates its two predictors on common separate calibration data. Inference is conditional on the fixed banks and covers training randomness and reset sampling. Do not count seed × start cells as independent. For a neural fit allow 20,000 Adam updates at 0.0003, batch size 64, at most 100,000 trainable parameters, no tuning on evaluation. Each family gets eight candidate slots per pool, equal access to forks, no extra simulator calls, one forward prediction per candidate action and observation outcome at deployment, and one continuation decision. Report actual training time and action evaluations. Analytical policies may leave budget unused. Charge the same probe cost even if a packet disappears.

| Reference | Rule |
|---|---|
| Always direct, always probe | Fix the first action and use the exact calibrated Bayesian continuation |
| Support oracle | Reveal support for continuation at the same fork, separately report the best support-aware first choice as an upper benchmark. This is the only privileged comparator |
| Bayesian | Enumerate observation probabilities and continuation success with fitted likelihoods and empirical action tables |
| Information gain | Maximize expected reduction in binary entropy in bits minus cost times one bit per reward unit, then apply Bayesian continuation |
| Recurrent | Train a 64-unit GRU by maximizing expected two-decision reward over complete logged forks using softmax choices, take greedy decisions at evaluation |
| RMA-style | Train a privileged support-conditioned continuation and a history encoder to imitate its support embedding, use the encoder at deployment and learn first-action values from the same forks |
| Latent without rollout | Same observation encoder and supervision as the predictive model, directly regress branch returns and continuation scores without forecasting future latents |
| Direct prediction | Predict terminal physical coordinates and success for each action from the same inputs and use the same enumerator |

### Secondary selection and reporting

Per seed train eight independently initialized predictive models. Regress the same frozen standardized physical target embedding for all eight, using a common teacher fitted once on fitting data only. Use a 16-dimensional encoder, 64-unit hidden layers and mean squared prediction error plus binary success cross-entropy with unit weights. Fit a shared linear physical reader on training teacher targets. On selection starts retain candidates within 5% of the lowest ordinary terminal position RMSE in metres, with an absolute tolerance floor of 0.1 mm. Require at least two eligible candidates in every pool. A tie takes the lowest candidate index. Identical winners contribute a paired zero.

Selector one minimizes squared error on Q(keep) − Q(erase) for each first action. Estimate the reference difference by forcing each branch and applying the same frozen exact Bayesian continuation with the received or missing packet on matched selection forks. Score predicted expected differences against these noisy realized differences, averaging both branches equally. Selector two minimizes latent MSE on the same forks and teacher scale. Compare realized success less cost of the two winners with the same exact planning rule on independent evaluation resets. The B contrast is selector one minus selector two. Evaluate both selectors at the same goals and on disjoint resets. Report a secondary reader sensitivity using a separately fitted linear reader per candidate without reselecting. Apply Holm at family level 0.05 to the two one-sided task tests using the same crossed standard errors. Assign p = 1 to an unavailable test and report why. Report selection overlap, tracking errors, Bayesian and other reference returns even if they outperform the winners. B cannot rescue A.

### Before release of any evaluation data

Reconcile [the inventory](SEEDS.md) against external and uncommitted runs with the operator. Reserve nonoverlapping fit, calibration, selection, training and test streams in a hashed manifest before freeze. Establish a separate clean validation bank for any redesigned task. Confirm both switch cells and a credible useful effect scale. Repeat power analysis with the final training and calibration pipeline. Require no spurious switches under exact zero-information control, a continuation reversal under a revealing control, and equal results for identical restored forks. Check finer grids, interpolation, horizon and sample budgets descriptively. Archive the approved version, hashes and software versions before any single test execution. Log any failed attempt and reason for rerun. No external registration, paid compute or run exceeding 24 hours without separate approval.

## Development decision · STOP before freeze

**A is currently untestable across these two tasks.** B remains secondary and unevaluated. No confirmatory result follows from these calculations. This draft is based on revision/phase-2-literature at e84a39173a0f4c653768b02655f82c1b13023e87. All percentages below refer to simulation.

| Validation setting | Ordinary decoding | Best fixed D / P | Oracle gain D / P over fixed | Net P minus D at cost 0.01 / 0.40 |
|---|---:|---:|---:|---:|
| Original walk, native | 98.44% | 100 / 57.81% | 0 / 7.81 pp | −35.38 / −74.38 pp |
| Original walk, intermittent | 69.38% | 100 / 57.81% | 0 / 7.81 pp | −36.16 / −75.16 pp |
| Dense walk, native | 98.44% | 46.88 / 40.63% | 34.38 / 7.81 pp | −33.81 / −72.81 pp |
| Dense walk, intermittent | 69.38% | 46.88 / 40.63% | 34.38 / 7.81 pp | −13.97 / −52.97 pp |
| Push, native | 98.83% | 50 / 50% | 50 / 50 pp | −0.51 / −39.51 pp |
| Push, intermittent | 69.53% | 50 / 50% | 50 / 50 pp | +23.85 / −15.15 pp |

Each walking assay has 32 validation resets paired across supports. Pushing has 512 validation noise draws paired across supports, only two physical modes and deterministic motion. Noise draws do not demonstrate generalization to new objects. Intermittent gate rates integrate the imposed missingness analytically. The net columns compare policies fitted on design with equal support prior. They include mechanical consequences. They are distinct from A's within-probe measurement contrast. Best fixed and oracle columns maximize empirical validation means for screening, which can be optimistic with many actions. They do not train a deployed policy.

The original screen returned turn25 at 4 cm and 10°. Action 1 is optimal under both supports after direct. The new screen selected 1 cm and 10°. Its direct optima are actions 1 and 6, its pivot optima 10 and 11, indexed from zero. The direct ceiling disappears. Even with intermittent feedback, the support-informed pivot succeeds at 48.44%, below the fitted direct policy at 60.63% before cost. The pivot oracle gain fell from 10.94 points on design to 7.81 on validation. No positive price reverses that average ordering under this benchmark. The 13 cm push has direct optima 0 and 2 and probe optima 0 and 1. Its native direct policy leaves only 1.17 points for the oracle. Under imposed dropouts the gap is 30.47 points. Only this artificial channel passes all gates.

### What can be powered

Across 64 bootstrap fits and 32 common validation starts, neither walking assay produced a coarse extra probe in either channel. More resamples of the same matrix cannot identify A. Native pushing also produced none. On intermittent pushing the 64 × 512 crossed cells contain 19,136 non-switches, 2,506 unstable and 11,126 stable switches. The pilot mean improvement is 0.000266 squared units, about one tenth of the proposed useful shift. This small pilot signal gives no basis for claiming the target effect.

With 2,000 resamples per design, K = 8 and N = 256 give 82.30% simulated power on intermittent pushing only. At K = 8 and N = 512 the corresponding power is 95.85% and the simulated null rejection rate is 2.15%. These are conditional on a shift of 0.0025 and reuse pilot variance. Some other grid points exceed the nominal null rate, including 7.85% at K = 32 and N = 128. No joint sample size is defensible. Simulated fits bootstrap a small development bank and use 2,048 calibration draws from that bank. They do not represent independent neural trainings or a disjoint final calibration set. The control evaluation and final power calculation are pending.

### Recommended next development study, subject to review

Separate the cost of obtaining a packet from the displacement penalty of pivoting. First use the same physical approach and fork in both arms and offer a paid additional sensor sample before the same continuation deadline. Acquire that sample from a real simulated contact trace with an explicit sensor window. Do not copy support labels or use final poses. Benchmark native and degraded sensing separately. This isolates measurement value but changes the first action to a sensing decision. To retain A's movement claim, also require a distinct pair of physical approaches matched on support-aware success and elapsed time on fresh design resets, then independently validate the original gates. Do not replace movement evidence with a sensing-only result. Review this change before further search.

### Reproduction of development evidence

Use the repository root and the pinned assets in research/microduck-sim/README.md. Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0, Matplotlib 3.10.8, MuJoCo 3.10.0, ONNX Runtime 1.23.2 and colorama 0.4.6 were used. Bench checks the walking checkpoint SHA-256. Set RL, BAM and WALK to the pinned source directories and policy file.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python revision/pilot.py > /tmp/ab-original.json
cmp /tmp/ab-original.json revision/pilot.json
python revision/dense_score.py > /tmp/ab-dense.json
cmp /tmp/ab-dense.json revision/dense.json
# Optional regeneration of development trajectories in original shard order
export PYTHONPATH="$BAM:${PYTHONPATH:-}"
out=$(mktemp -d)
for i in 0 1 2 3 4 5 6 7
do
  python revision/dense.py "$RL" "$WALK" "$i" 8 > "$out/$i.rows" || exit 1
done
cat "$out"/*.rows | gzip -n -9 > "$out/replay.gz"
cmp "$out/replay.gz" revision/dense.jsonl.gz
```

Both scoring scripts produced byte-identical JSON on repeat execution. A fresh process replayed all 64 branches of the first new reset byte for byte. The full 4,096-trajectory bank was generated once. A third-party reproduction remains outstanding.

## Amendment 2 · A1 + A2 + B · approved for development only

Written before generating the following fresh exploratory bank. Prior exclusions in SEEDS.md apply. Use MuJoCo starts 2026121300–2026121363, first half design, second half validation, paired supports. Keep the dense continuation menu, 1 cm / 10° sustained turn25, and original deadlines. Use new development streams 30–49 under the existing namespace. No additional search on validation.

* A1 offers the 25-tick RMS proprioception packet at the 0.5 s fork of the same direct trajectory for a price, versus receiving no packet. No new action, elapsed time or extra simulator information. Replay both conditions on the same recorded branches. Show native reception and intermittent reception (10% loss when purchased). Ordinary no-packet accuracy is chance by construction. A1 cannot validate A2.
* A2 compares 0.20 m/s straight with 0.23 or 0.26 m/s straight, all lasting 0.5 s. These change speed without the prior pivot penalty. Choose the alternative with smallest absolute gap in design support-aware success relative to ordinary, breaking ties by lower speed. Require distinct actual approaches (mean paired endpoint separation at least 1 mm), absolute oracle gap at most five points (half the required oracle gain), and the previous gates on validation. Report native and 60/10 intermittent channels separately. This matches average achievable success only. Report support-specific values too. Keep pushing results unchanged.
* For B exercise the selection code only, using the first 16 starts for fitting, next 16 for selection and last 32 for evaluation. Use eight pools of eight bootstrap models predicting the frozen standardized terminal pose and success table per branch, support and continuation, ordinary position RMSE matching as above. Use the same likelihood and exact continuation reader across candidates to isolate forecasting. Compare selection by predicted versus realized packet value error and by standardized pose MSE. Report descriptive net reward only for A2 intermittent. This small physical representation proxy is a pipeline check. The neural teacher comparison remains pending.

## Amendment 3 · One bounded exploratory matching screen

Amendment 2 failed the oracle match by 29.69 points on validation. Retain all of it. Do not query that validation bank again for design. Before simulating new starts, specify one final local search for a smaller velocity change, restricted to 0.18, 0.19, 0.21 and 0.22 versus 0.20 m/s. Keep duration, support, target, payoff, full menu, 1 mm and five-point criteria, both observation channels and A outcome unchanged. Use new development IDs 2026121400–2026121431 for design only. Restrict candidates to those meeting both separation and oracle criteria on design. Rank by smallest absolute oracle gap, then greater separation, then listed order. If none pass, stop without validation. Otherwise evaluate only the chosen pair once on 2026121432–2026121463 and use pilot streams 50–55. No change to B or A1. No test allocation. Do not expand further.

## Amendment outcomes · STOP

See [A1, A2 and the B proxy](DEVELOPMENT.md). No validated movement pair, no calibrated joint sample size and no neural B result. The A2 movement claim remains unresolved. The protocol is unsuitable for freeze.

## Amendment 4 · User selected A1 as the new primary

[Current A1 proposal](A1.md) supersedes the switch prediction endpoint and associated power design before further development collection. Retain the old record above. No freeze.

## Amendment 5 · Same evidence across action sets

[Exploratory menu experiment](MENUS.md) leaves the A1 primary and its proposed decision rule intact. Earlier development records are reused only on the fitting, calibration and selection side. No confirmatory release.

## Amendment 6 · Two-decision development screen

See [same packet, one decision later](TIMING.md) for the pilot design before collection. No protocol freeze.

## Amendment 7 · Correction opportunities

[Development specification](RECOVERY.md) for a fixed three-command horizon, varying delivery time, feedback rights and physical conditions separately. No freeze.

## Amendment 8 · Contact-specific evidence

[Prefix study](PREFIX.md) specifies exploratory steps 1–2 before collection. Existing screens remain archived. No confirmatory freeze.

## Amendment 9 · Order of preceding loads

[Development specification](MEMORY.md) for the archive audit and synthetic memory controls. No freeze.

## Amendment 10 · Predicting loss of recoverability

[Development specification](CONSEQUENCES.md) for action-dependent forecasts under parameter shift. This is separate from the stopped purchase experiment. No freeze.

## Amendment 11 · One feedback update

[Exploratory suffix replanning](FEEDBACK.md) uses previously inspected development data and fixed first commands. No new primary or freeze.

## Amendment 12 · Three counterfactual branches

[Development specification](BRANCHES.md) for keeping, correcting or taking an extra movement. Reuses exposed simulation starts. No new primary, test allocation or freeze.

## Amendment 13 · Hybrid physics pilot

[Hybrid development plan](HYBRID.md) specifies pushing first, under imperfect dynamics, with the original simulation goal and price. No new primary, freeze or test allocation.

## Amendment 14 · Online adaptation

[Development specification](ADAPT.md) for unfamiliar force laws and equal online planning budgets. A1 remains unchanged. This is exploratory, without a protocol freeze or confirmatory data.

## Amendment 15 · Does sensor access change the movement?

The approved pivot concerns the decision relevance of uncertainty. [Development design](FORK.md) introduces matched histories, sensor permission and signed movements in both tasks. It is an exploratory falsification study. Preserve A1, all exposed results and the human gate before any confirmatory design or freeze.

## Amendment 16 · Command calibration feasibility, 16 December 2026

Proceed with [the proposed simulation pilot](WINDOW_NEXT.md) including both grids, both direct state comparisons and the additional public policy screen. Use [the recorded seeds](SEEDS.md). Follow the paired design with a single family, unchanged reader fit and 0.05 fee. Fit the bit on fitting starts only. Score exact conditional expectations on all validation starts. The public rule uses four neighbors sharing the first command. Report paired start standard errors. Test the zero-change control by duplicating one member with identical signal laws and outcomes. Replay boundary walking branches without snapshot restores. Keep physical records locally and archive compressed decision inputs with regeneration code. No model selection, training of neural policies, change of A1, test or protocol freeze.
