# When Is an Exploratory Step Worth Taking? — work plan

**14 December 2026 · Phase 3 · internal planning.** The release target is **at least 4/5 on every criterion**. The lowest rating governs readiness. A plan earns no points. Keep [A1](A1.md) as the current draft primary and B as secondary until the author explicitly chooses otherwise. No test, collection, freeze, new thesis or submission is authorized by this document.

[Evidence required for each score](SCORECARD.md#minimum-standard-for-the-next-review) · [Analytical check and worked example](RECOVERY_WINDOW.md) · [Prior work](RECOVERY_PRIOR.md) · [Journal](JOURNAL.md)

## Order of work

| Review | Work product | Decision |
|---|---|---|
| First | Full-text comparison and archive-only feasibility curves from lot 1 | Is there a distinct scientific prediction and a nontrivial decision to learn? |
| Second | A prospective development bank, with both original operating points retained | Are both tasks informative under independently justified constraints? |
| Third | Paired transfer and movement-rule swaps, including the strongest simple controls | Is there evidence for learned planning, a narrower measurement study, or neither? |
| Fourth | One author-selected claim, calibration and power report, verified build | Freeze only with explicit approval and a defensible sample size. |
| Final | Single test report, short paper, clean replay and two reviews | Release only after a separate decision and a minimum score of 4/5. |

Prepare the build and paper outline in parallel with feasibility. Do not book a confirmatory run until a small timed rehearsal gives the storage, compute and time per independent start. Keep a log of any planned computation over 24 hours or requiring payment and obtain separate approval beforehand.

## What is blocking the paper?

| Observation from development | Implication for the next decision |
|---|---|
| [A1](A1.md) gained 1.60 and 1.58 points over price only. A binary example explains almost that entire scale. | Keep the result. It cannot establish that a neural planner is needed. |
| [Changing continuation menus](MENUS.md) and [changing feedback rights](RECOVERY.md) moved decisions but left little margin over simple controls. | Stop searching for hand-picked command subsets. Test transfer to a different physical requirement with a fixed action library. |
| [Signed probes](FORK.md) yielded 1/64 and 37/512 switches for the paired planner. Perfect readings allow 3/64 and 41/512. | On those banks even perfect sensing misses the 10% development criterion. The ceiling concerns a planner told the paired context. A robot with hidden reset or object uncertainty faces a different problem. |
| The rollout trailed local Bayes by 2.50 and 2.11 net points. Both descriptive intervals included zero. On pushing, exchanging only the movement rule cost 5.31 points [2.59, 8.09]. | Test the decision independently of the continuation policy. Keep a strong analytical reference. Five refits do not supply five independent training datasets. |

## Recommended experiment for author review

**Can a world model predict, before a physical probe, when the resulting measurement will enable a useful correction under a previously unseen task requirement?**

A robot facing the same contact can be asked to land within a narrow or a wide target. The same sensor may be unhelpful at both extremes. In between, different continuations can succeed on different surfaces. The challenge is to predict the change in decision from physical consequences, without retraining on each tolerance.

There are two distinct possible contributions. Pursue the first as a prerequisite to the second.

1. **Experimental method.** Predict where sensor permission will change a refusal into a purchase. Test that prediction against a paired physical intervention on new starts. Show when the privileged prediction fails for a partially informed controller. An algebraic identity by itself is insufficient.
2. **Learned planning.** Test whether an action-conditioned model of future trajectories transfers that decision better than a direct predictor and simple controls when task requirements or dynamics change. Require a separate ablation to attribute any gain to latent rollout or to a JEPA loss.

Neither replaces A1 by default. If the intended paper is about buying a measurement after fixed motion, A1 remains the relevant comparison. If it is about moving in order to learn, the new question requires an explicit thesis decision before confirmation.

## Milestones in dependency order

### 0 · Establish priority and check the logic

- [x] Record the [nearest competing claims](RECOVERY_PRIOR.md), draw the boundary of the paired result and [check the decision calculation](recovery_window.py) on constructed cases.
- [ ] Read the closest methods and supplements in full. Compare their interventions, observables, action costs, guarantees and transfer splits line by line. Ask an independent reviewer to attack the narrowest remaining difference.
- [x] Produce a [claim table](WINDOW_PRIOR.md#claim-and-falsification-ledger) with one sentence per proposed advance, a nearest counterexample and the observation that would refute it.

**Exit.** If the proposed advance already follows from the closest method and does not change a deployment decision, drop the priority claim. Do not spend a training budget to re-establish it.

### 1 · Determine whether there is a decision to learn

**Archive work completed, 14 December.** [Specification](WINDOW_DESIGN.md) · [Results and stop decision](WINDOW.md) · [New physical design for review](WINDOW_NEXT.md). The following items preserve the plan. No neural training.

1. Keep the two signs, direct option, ordinary commands, target centers and 0.05 price from [the last bank](FORK.md). Preserve its original results. Use the existing 1 cm walking and 4.5 cm pushing tolerances as anchors. For a separate diagnostic, vary only the public position tolerance. In walking retain the heading, dwell and upright checks, assigning infinite error to a hard failure. In pushing reconstruct final absolute distance for every suffix. Verify the anchor masks before any sweep.
2. Compute the [first feasible and first shared radii](RECOVERY_WINDOW.md) once per paired context and motion. Report the full curve at its breakpoints, including empty intervals, failed starts, blind purchases, sign changes and refusals. Publish each task and family. Repeated tolerances never increase the sample size.
3. For a new physical pilot specify the operating tolerances and their weights **before viewing new outcomes**, justified by a target specification or an independently chosen range. If no such distribution is defensible, report curves only. No selection of high-yield tolerances, no deletion of failures and no reweighting to pass. Use a fixed menu and a separate finer grid to check discretization.
4. Distinguish the privileged paired calculation from the best rule based on public history. Include an exact finite public-history control that marginalizes hidden settings before optimizing. On continuous histories estimate a feasible rule by cross-fitting and evaluate it on disjoint starts. A fitted rule supplies achieved performance, never an upper bound on all possible controllers.
5. Predefine one additional **physical** intervention if the task requires it, such as a shorter remaining stopping distance or a changed turn target. A changed target needs new pose records when the archive retains only errors to one target. Record physical rationale first, prohibit a search over alternatives on validation, and keep the original bank as a negative control.

**Deliverable.** A feasibility table, full curves and an archive replay script. Separate the fraction of switches from the expected gain of acting on them. A 10% switch rate and a ten-point gain are different conditions.

**Gate for the proposed next pilot.** In each task check at least 10% paired switches and 10% refusals, at least ten raw success points from perfect state knowledge over the best fixed continuation at matched motion, pre-probe balanced hidden-state decoding below 75%, and a simple baseline in the 20–80% success range. Report the baseline and motion chosen in the specification, uncertainty, and any saturation. Require genuine changes of optimal continuation. Keep any previous gate failure on record. These are development criteria, not findings. Any adjustment needs prior justification independent of model scores. If opportunities remain rare or the achievable margin does not cover the planned useful effect, stop the learned-superiority path for review.

### 2 · Test transfer at equal information and cost

Proceed only after a viable design. Record families, held-out development conditions, price, reader, training budget, hardware and metrics before training.

- **Inputs.** Each policy sees the same ordinary history, candidate commands, remaining budget, target and tolerance. No active world, simulator ID, validation coefficient, success mask or future bit before choosing. Keep low-level feedback identical. Hold out entire resets, objects and requirements. Split before creating alternative tolerances. Report interpolation, unseen requirements, unfamiliar dynamics and their combination separately.
- **Model.** Learn an action-conditioned transition over the probe and each following command. Predict the joint distribution of the response and terminal errors, including failures, then score many tolerances from one forecast. Preserve correlation between the response and outcome. Compare with a one-pass joint predictor trained on exactly the same trajectories. A direct predictor of success at the requested tolerance is an additional control. Compare latent rollout with and without auxiliary embedding supervision. Avoid tuning on evaluation families.
- **References.** Immediate, always positive, always negative, best fixed option chosen on calibration, optimized blind, calibrated information gain, empirical Bayes, a direct recurrent policy, RMA-style adaptation and a latent model without rollout. Include analytical Bayes with its extra equations labeled, plus a separate privileged oracle. Ensure the local estimator has more training examples than neighbors per command. Otherwise report its equivalence to the frequency estimator. Publish label counts, action calls, tuning trials, latency and parameter counts.
- **Attribution.** Replay denied and granted access on identical histories. Mask the reading after the same selected motion. Exchange only the movement rule with a common downstream controller. Report net utility, false purchases, missed purchases, changes of direction, threshold errors and first failure time. Use zero signal, perfect signal, permuted readings, a shared successful plan, irreversible failure and a case requiring different corrections. Compare numerical resolution, remaining horizon and planning samples. Recheck the [three historical anomalies](AUDIT.md).

**Gate.** Five or more paired initializations. On fresh development starts require at least one net point and positive lower descriptive limits on both tasks over the locked controls, including when swapping only the movement rule. Also require a positive lower bound for use of the reading on chosen movements, averaged over all starts. Preserve adverse results. If a simple method matches the rollout, investigate a measurement or benchmark contribution separately. A gain over a weak predictor alone cannot justify a world-model claim.

### 3 · Select one thesis, plan power and freeze

**Human decision required.** Write the full candidate amendment to [protocol.md](protocol.md) only after deciding which contribution the evidence supports. Keep every earlier amendment and the A1 result. The following candidate is for planning a learned-planning test only.

- Use a common rule to select **one** comparator per task before confirmation. Choose the strongest eligible deployable baseline on a separate development selection bank under the same reader, with a deterministic tie order and no test-time reselection. Record the exact comparator for each task. Use the same downstream controller and change only the movement rule. The full-policy and JEPA contrasts remain secondary.
- Use paired net utility, success minus 0.05 per optional movement, per independent reset or object. Average paired conditions within a start using prespecified weights. Require superiority on **both** tasks. Proposed minimum useful mean difference is +0.01. For a claim of at least one point, require the one-sided 95% lower limit above +0.01 on each task. Predefine how to report positive but smaller effects, uncertainty and adverse signs. No equivalence claim without a separate justified margin and test.
- Simulate the full decision rule using development variance, paired fit and reset effects and their interaction. Include independent training banks if claiming generalization across training samples. With a fixed bank, condition the claim on it. Use at least five independent fits and increase that count if fit variability dominates. Check null calibration at the +0.01 boundary and asymmetric nulls, coverage, rare switches and zero variance. Plan power at a plausible effect **above** the margin, for example +0.02 only if justified by development. Report sensitivity and Monte Carlo uncertainty. Require controlled type-I error at 5% and at least 80% joint power. If infeasible, stop. The earlier A1 sample size cannot be reused.
- Fix splits, seeds, exclusions, handling of missing branches and attenuation across groups. Reconcile [seed history](SEEDS.md) with external runs before reserving unused test IDs. Specify one conjunction, limited secondary tests with Holm correction, and mark all other analyses exploratory. Obtain approval for the exact protocol and freeze its hash before collection. External preregistration, paid work or runs over 24 hours need separate approval.

### 4 · Confirm once and retain the result

Run a complete rehearsal on development only. Check hashes, controls, masking, action counts, interval coverage and report generation. Use the frozen test once after approval. Archive all starts, failures, checkpoints, predictions, action indices, seeds, versions, runtime and deviations. Log any invalid run and its cause. Never replace the endpoint, comparison or seed set after exposure. Report both tasks even if one fails. A failed primary cannot be rescued by promoting a subgroup.

### 5 · Make the paper readable and independently reproducible

Start the reproducibility infrastructure alongside lot 1. Defer the results rewrite until the evidence is settled.

- **Paper.** English main text of 8–10 pages excluding references and appendices. Page 1 gives the decision, numbered contributions and primary effect with interval. Pages 2–3 cover competition, notation and assumptions. Pages 4–5 describe method and protocol. Pages 6–8 report both tasks, the mechanism and failed controls. The remaining space covers numerical sensitivity, scope and conclusion. Use one paired example, one threshold figure, one results plot and a table mapping claims to evidence. Move the historical studies into an indexed appendix or removal ledger. Preserve nulls. Label simulation in title and abstract. Check authorship, affiliations, acknowledgments and venue disclosure requirements before submission.
- **Build.** Pin Python, packages, MicroDuck RL, BAM and the walking policy with hashes at repository root. Check asset licenses before redistribution. Provide `make verify` for archived figures, scores, tables, LaTeX macros and PDF, and `make reproduce` for a fresh run. Test a clean container. State numeric tolerances and rendering dependencies. Record time and hardware. Reconcile all retained numbers against [claims.csv](claims.csv). Qualify or remove unverifiable figures with a reason.
- **Review.** Two readers receive the paper alone, one for statistics and method, the other for novelty and clarity. Record objections and responses in at most two rounds. Seek an independent clean-clone replay. Keep the anonymous package private. Treat a future supervised hardware pilot as a separate transfer study.

## Next review decision

The [targeted full-text comparison](WINDOW_PRIOR.md) removes broad priority claims. Full access to Merkhofer (1977), citation chains and independent critique remain open. The [archive-only part of lot 1](WINDOW.md) failed the original two-task screen. Work on the [archive build](window_verify.sh) and [paper outline](WINDOW_NEXT.md#editorial-preparation-without-changing-the-manuscript) has started. Review the [proposed command calibration study](WINDOW_NEXT.md) before any new collection. A1 remains primary in the draft. The [six ratings](SCORECARD.md#minimum-standard-for-the-next-review) remain provisional.
