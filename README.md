# Probe or Step

**Physical memory and action · Study 02 of 02**

[Next steps](nextstep.md) · [Architecture decisions](ADR/README.md) · [AI decisions](AIDR/README.md) · [Paper and build](paper/README.md) · [Study 01 · Physical-JEPA](https://github.com/CLMNTGQ/Physical-JEPA/blob/main/paper/main.pdf)

Begin with what can be forecast before trying the target pair. Then ask whether acquiring a reading changes the action enough to repay its cost. This paper uses its own controllers. The series order is conceptual.

The [12 December manuscript](paper/main.pdf) and [later development journal](revision/JOURNAL.md) cover different stages. The [16 December calibration pilot](revision/CALIBRATION.md) missed the full feasibility screen on both tasks. [A1](revision/A1.md) remains the draft primary for a fixed-motion measurement purchase. The [1B correction study](revision/correction_window.md) found two starts with incompatible corrections after a negative yaw pulse when allowing an additional 100 ms. The history policy used neither opportunity and performed worse overall with the longer turn. [MuJoCo replay](revision/correction_example.jpg) · [Per-start decisions](revision/correction_rows.csv) · [Reproduce](revision/correction_data.md).

**When Is an Exploratory Step Worth Taking? Memory and Information Value in Locomotion and Pushing**

**[Neural contact JEPA](research/contact-jepa/README.md)** An action-conditioned neural model predicts three future motion embeddings. On 24 fresh MicroDuck starts, forecasting roll feedback changed decisions without a clear utility gain. [Architecture](research/contact-jepa/architecture.pdf) · [Paired evidence](research/contact-jepa/comparison.pdf) · [Manuscript §16](paper/main.pdf)

**[Does a controller roll to learn or to move?](research/active-route/README.md)** In continuous 35.2 s MuJoCo missions, mixing walking and rolling beat either fixed gesture family. Forecasting roll feedback showed no clear advantage. Replaying all 15 additional rolls selected by the latent model exposed sensitivity to planning resolution. [Manuscript, section 15](paper/main.pdf)

**[When should a controller forget a contact?](research/two-timescale/README.md)** After a hidden change, adaptive memory improved late pushing utility by 0.208 over fixed smoothing. In continuous walking, predicting an independent reset on the same support improved control even with only the latest contact. Selective testing succeeded in a controlled delayed-release task. Its benefit remains unproven for robot first movements.

**Multi-step studies.** [Sequential pushing and delayed information](research/sequential-pushing/README.md) · [Continuous MicroDuck pilot](research/sequential-microduck/README.md) · [Manuscript](paper/main.pdf)

A recurrent predictor improved 16-second pushing utility by 0.308 over a latest-transition predictor under held-out viscous drag. The hybrid first-choice planner selected ordinary actions on all three routes across three fits. A delayed-release control shows how the expected return of a diagnostic action depends on the persistence of the hidden property. In 17.6-second continuous biped missions the baseline already reached 94 of 96 checkpoints on persistent contact.

**Short-horizon studies.** [Task-aligned representation](research/task-latent/README.md) · [Prior cues](research/when-to-probe/README.md) · [Trace availability](research/availability-gate/README.md)

MicroDuck can walk immediately or spend its first movement testing the support. A frozen world model encodes gyro and joint measurements, predicts the consequences of candidate commands in latent space, and scores the predicted terminal poses against a target. We test two decisions separately. Does imagination improve the next command after sensing? Can the planner foresee that benefit early enough to choose a diagnostic gesture?

On the primary simulated goal, the latent rollout planner succeeded in 247/256 cases, compared with 239/256 using the same encoder without a rollout, 234/256 for direct geometry prediction and 249/256 for the Bayesian reference. Feedback recovered 26 successes through continuation choices. Anticipating that feedback changed no first choices in this experiment. Physical transfer remains an open test.

**Body-roll diagnostic.** [Simulation illustration, value decomposition and paired development results](research/roll-probe/README.md)

**Three first movements.** [Foot-load measurements, belief update and independent decision test](research/weight-shift/README.md)

**Prior-information intervention.** [Frozen design, measured effects and the prior decision boundary](research/prior-intervention/README.md)

**When does probing pay?** [Geometry forecasts, paired first-action gains and feedback attribution](research/geometry-probe/README.md)

**Learned world model.** [RSSM checkpoint, held-out decisions, Bayesian comparison and physical pilot schedule](research/world-model-v1/README.md)

**MuJoCo simulation.** [Paired-rollout results, Bayesian forecasts and reproduction](research/microduck-sim/README.md)

**Working manuscript.** [Read the paper (PDF)](paper/main.pdf) · [LaTeX source](paper/main.tex)

**First research result.** [Academic note and exact decision boundary](research/academic-note.md) · [Physical pilot protocol](research/pilot-protocol.md)

## 1. Publication claim and scope

The intended contribution is a way to **predict and externally evaluate the goal-dependent value of a physical interaction before taking it**. Four elements belong in the paper together:

1. A two-stage decision problem with an exact oracle at small scale, known failure cases and a measure of decision regret.
2. An executable comparison of predictive representations, a direct value predictor and classical system identification under matched information and budgets.
3. A randomized physical protocol with repeated branches that distinguishes the total benefit of probing from the additional value of its sensory history.
4. Evidence that the finding transfers across goals, sessions and at least one independently implemented dynamics family. The physical claim is specific to the tested robot and conditions.

**What prior work establishes**

| Prior work | Established result | Question left for this project |
|---|---|---|
| Klenske & Hennig, JMLR 2016, dual control | Control can account for what a future observation will teach the controller. | Can a learned model quantify this benefit accurately enough to choose a first movement on hardware? [Paper](https://jmlr.org/papers/v17/15-162.html) |
| Aoyama et al., CoRL 2025, Poke and Strike | Task sensitivity and uncertainty guide exploration and the transition to execution. | Can we estimate the **net gain over immediate adaptive execution**, and check that estimate when the requested tolerance changes? [Paper](https://proceedings.mlr.press/v305/aoyama25a.html) |
| Sobanbabu et al., CoRL 2025, SPI-Active | Informative commands improve identification and sim-to-real transfer in legged systems. | When does information about dynamics improve the next decision enough to pay for collection time? [Paper](https://proceedings.mlr.press/v305/sobanbabu25a.html) |
| Fujii & Murata, deep active inference | A hierarchical learned model can switch between exploration and goal-directed real-robot manipulation. | How well calibrated is the gain predicted before the switch? [Paper](https://arxiv.org/abs/2512.01924) |
| WorldOracle, 2026 preprint | Paired real executions test action-conditioned predictions in manipulation. | Can randomized sensing and feedback branches test the **value of the information** for a downstream decision? [Paper](https://arxiv.org/abs/2610.18826) |

Before freezing the protocol, update the review on value of sample information, belief-space planning, conditional treatment-effect calibration and active system identification. Record close counterexamples to the proposed novelty. AMI publicly emphasizes prediction in representation space and action-conditioned planning on real sensor data. This motivates the project, without assuming access to an internal AMI evaluation rubric. [AMI Labs](https://amilabs.xyz/)

## 2. Define what the experiment estimates

Let a goal specify a target pose, position and heading tolerances, a minimum dwell time and a deadline. A successful episode reaches the tolerance region, stays there for the dwell time and finishes before the deadline. The clock starts **before** the first action and runs through sensing, planning and movement. A fall or task-related operator intervention counts as failure. Report terminal pose error, elapsed time and interventions separately.

At the first decision there are two branch families: a short probe followed by a feedback policy, or an immediate task movement followed by a feedback policy. Both use a common decision interval and can update from normal movement. Start with one probe primitive fixed on development data. If several probes are admitted later, freeze the rule that selects among them before testing. Freeze both continuation policies, their action menus and their compute budgets. A branch value is the success probability of this **specified policy**, not the optimum over all possible controllers.

For pre-action history and goal x, define:

- **Net decision value** Δ(x) = P(success | assign probe, x) − P(success | assign direct, x). Predict it before either movement. Time spent probing is already charged through the deadline.
- **Incremental value of diagnostic history** I(x) = P(success | probe, rich feedback, x) − P(success | same probe, reduced feedback, x). Give both policies the same post-probe pose estimate, clock and future sensory stream. Only the rich policy gets the transient IMU and joint trace from the probe for choosing the next action. Train or validate the reduced-feedback policy under its actual interface. This contrast measures the value of those additional channels for these policies. Pose itself can carry information.
- **Decision regret** is the expected loss from choosing the worse branch. With two branches and an oracle for their values, regret is |Δ(x)| whenever the selected sign is wrong, and zero otherwise. Thus the mean absolute value-prediction error bounds regret for the sign-based decision rule. This is a sanity check and metric rationale. The empirical contribution is the test of these quantities on hardware.

Randomization identifies average branch differences over comparable episodes. Two outcomes of the same individual hardware run cannot be observed. Estimate group or block effects, and mark near-zero effects whose sign the data cannot resolve. Use independent evaluation repeats or cross-fitting if estimating a best-branch reference to avoid winner's bias.

**Falsifiable hypotheses**

| ID | Prediction | Result that changes the paper |
|---|---|---|
| H1 | With a common deadline and initial-state distribution, net probe value varies with goal tolerance. At least one prespecified goal regime justifies probing, and another favors direct action or is practically equivalent. | Direct feedback already suffices across regimes, or sensing cost dominates throughout. Quantify the boundary. |
| H2 | A stochastic model that conditions later actions on simulated feedback estimates net gain better on held-out goals than a matched model that ignores future updates. | Similar calibration and policy value indicate that explicit prediction of feedback added little. |
| H3 | Some benefit persists in the rich-versus-reduced comparison for an identical physical probe. | Improvements are explained by mechanics, timing or the shared pose estimate. Narrow the information claim. |
| H4 | A model trained to predict dynamics can reuse its predictions for new goals at least as effectively as a predictor directly trained to score the two branches. | If direct value prediction or Bayesian system ID wins, report the regime, data requirements and cost of the predictive model. |

## 3. Experimental ladder

| Level | Experiment | Deliverable and exit criterion |
|---|---|---|
| Exact reference | Two latent regimes, noisy diagnostic and ordinary movements, finite continuation menu. Enumerate observations, transitions and decisions. Sweep diagnostic reliability, time cost and goal tolerance. | Exact branch values and optimal decision boundary. Check uninformative sensing, free perfect sensing, identical continuations and a direct action that is itself informative. Confirm regret by enumeration. |
| MicroDuck simulation | Use the upstream MuJoCo robot and a fixed walking policy. Randomize a physically plausible response to commands, initial pose, gait phase and latency. Independently vary appearance. Replay identical simulator states for all branches. | Matched branching dataset, sensor ablations, full learning curves and closed-loop trials with non-oracle inputs. Relate simulator effects to measured hardware pilot effects. |
| Independent simulation | Planar pushing with hidden object-table dynamics. A short nudge or a direct push precedes the final directed push. Use the same two-stage estimator, clock, goals and metrics, with a separate observation/action adapter. | A second dynamics family tests whether calibration and decision-value findings survive a change of embodiment and contact. Separate model training by domain; report zero-shot transfer only if separately tested. |
| Physical MicroDuck | Randomize trials on a rigid and a compliant backing of matched visual appearance. Use several pads/specimens, headings and collection sessions. Test an additional unseen backing if the pilot shows reliable signal. | Randomized branch effects, prospective closed-loop comparison, uncertainty by session, diagnostic failures and overhead. Distinguish generalization to a new session, a new specimen and a genuinely new material. |

An exact unit case uses equally likely hidden regimes and two continuations, each successful only in its matching regime. If ordinary movement yields no clue, direct success is 0.50. An 80%-reliable probe followed by the matching continuation succeeds with probability 0.80 before timing costs. If the probe independently leaves enough execution time with probability 0.75, net gain is 0.80 × 0.75 − 0.50 = 0.10. With a loose goal that accepts either continuation, the same observation has zero decision value and the probe loses 0.25 to the deadline. These numbers specify a synthetic test with known answers.

For a negative control, vary visual appearance while leaving the backing unchanged. Check whether a classifier can identify the backing from pre-action camera frames or static sensors. Counterbalance pad location, setup order, charge and day. If the stationary robot already reveals the backing through joint loads, give every method this information and report how much value is left for the motion. Rescore fixed, goal-independent trajectories across tolerance bands during development. For claims about goal-conditioned behavior, run fresh episodes with the actual goal supplied to each policy.

## 4. Models, training and comparison

**Candidate world model.** Begin with a recurrent belief state over a persistent hidden dynamics context and a changing pose/motion state. Encode action history, inertial and joint observations and an onboard target observation. Learn to predict a distribution over future sensor features, egomotion and target-relative state for a candidate command. Sample plausible post-action observations and update the belief separately for each imagined branch. A continuation sees only its imagined sensor history. Sharing a hidden simulator label or choosing a continuation with hindsight would give the planner privileged information.

Use short multi-step predictive training with held-out-episode likelihood or proper scoring rules for probabilistic outputs. Learn the pose or goal readout on the training partition only and disclose any external pose supervision. Recompute goal success from predicted endpoint, dwell and timing. A calibrated empirical residual distribution is a viable first uncertainty model. Compare a compact recurrent state-space model with an action-conditioned joint-embedding predictor only after the simple model works. For the latter, document the anti-collapse objective and check representation variance, action sensitivity and multi-step drift. LeWorldModel is a reproducible latent-prediction reference. [LeWorldModel](https://le-wm.github.io/)

| Comparator | What it tests |
|---|---|
| Always direct, adaptive from the first movement; always probe | Both fixed acquisition policies. Direct gets the same sensor channels during ordinary motion. |
| Bayesian system ID plus lookahead | Small calibrated regime or response-gain model, same sensor features, goal cost and action menu. A strong low-dimensional control baseline. |
| Task-informed exploration | Adapt the Poke and Strike stopping principle to the same primitive menu and deadline. Fit task sensitivity and stopping thresholds on the development partition, document differences from the published algorithm, and account for privileged simulation labels. |
| Expected information gain | Probe according to expected reduction in regime uncertainty, with cost or threshold tuned on validation. Separates information about dynamics from value for this goal. |
| Direct branch-value prediction | Predict both branches' success directly from pre-action history and goal using the same training trials and outcome labels. Tests the incremental benefit of predicting futures. |
| Matched world model with belief update disabled during lookahead | Same backbone, branch samples and compute ceiling. Isolates the value of planning for future feedback. |
| Privileged reference | Exact finite oracle in the toy problem; simulator state or known regime in simulation. On hardware, a regime-informed comparator is a reference controller, not an oracle. |

For each candidate first action, sample a post-action observation, update the belief, choose the next primitive from that belief and estimate goal success on fresh conditional rollouts. Use independent selection and scoring draws to limit optimistic action selection. Log the two estimated branch probabilities and Monte Carlo standard errors before the first movement. Test sensitivity to sample count and decision latency.

Record data budgets, effective horizon, number of sampled futures, hyperparameter-search budget, hardware and seeds. Give competitors identical test-time sensors and development splits. If a method uses more training supervision, add a matched-supervision comparison. Run cheap sensor-only models first, then quantify any gain from vision over a shared visual pose front end. Use several independent training seeds; five is an initial simulation budget.

## 5. MicroDuck application

Use the stock walking controller. The research layer selects bounded velocity primitives at a slower cadence, logs the predicted values of both alternatives, observes the response, updates the estimate and chooses the continuation. Place a calibrated visual target in front of the robot and an independent external camera above the arena. Use the onboard view for target-relative pose during deployment. Reserve overhead measurements for labels, calibration and scoring. Document all coordinate frames and the visibility limits of the target throughout the turn.

| Component | Implementation contract | Acceptance test |
|---|---|---|
| Robot and simulator adapters | One interface for stamped observations, velocity intent, observed command application, freshness and stop. Pin firmware, gait checkpoint and simulator revision. Inspect the installed protocol before field use. | Replay recorded traces through both adapters. Verify command signs, units, axis conventions, missing channels and timeouts. |
| Synchronized recorder | Log camera frame time, IMU, measured joint positions/velocities when exposed, commanded and reported applied twist, decision time, first motion and external pose. Save goal, branch assignment, session, specimen, seed and calibration. Store raw streams plus a versioned episode index. | Measure clock offset and drift with an observable synchronization event at session start and end. Report p95 synchronization residual and frame loss. Treat applied twist as command telemetry; verify actual movement externally. |
| Physical setup and primitives | Mark start poses on a flat arena. Evaluate a short low-amplitude pivot or weight-transfer proxy available through stock velocity control. Select amplitude and duration on pilot data. Independently calibrate overhead pose and tag placement. | Between-backing response must be distinguishable from within-backing repeat variability. Check that pose error is small relative to the narrowest goal tolerance. |
| Planner and execution | Train on a workstation. Run replay, shadow decisions on robot, then bounded live trials. Compare onboard CPU inference with workstation reference. Include end-to-end delay, renewals and stale observations in the state machine. Operator stop takes priority. | Demonstrate predictable expiry on a lost command or stale observation. Measure median/p95 decision latency, jitter and controller timing under load. Select the decision interval from these measurements. Log violations as outcomes. |
| Analysis and reproducibility | Immutable episode IDs, configuration hashes, raw data checksums, split manifests, exclusions and independent scoring from raw pose. | Rebuild a representative trajectory, both pre-action predictions and the final success score from one episode ID. Reproduce the main figure from a clean checkout. |

Suggested implementation order and file ownership within the repository:

| Planned path | Responsibility |
|---|---|
| `src/probe_or_step/envs/` | Exact finite problem and MuJoCo adapters, hidden parameters confined to simulator and scorer |
| `src/probe_or_step/robot/` | Sensor synchronization, command lease, recorder, replay and shadow/live runner |
| `src/probe_or_step/models/` and `planning/` (within the package) | Belief update, transition sampler, Bayesian baseline, direct value predictor and two-stage planner |
| `protocols/` and `configs/` | Frozen goal and branch definitions, randomization seeds, resource budgets and pre-analysis plan |
| `analysis/` | Independent scoring, calibration, statistical intervals and figure regeneration |

Start with a fixed, visible fiducial as the shared onboard pose front end. This keeps detection quality measurable. As a validation target, require reference metrology error below one fifth of the narrowest positional and angular tolerances, or widen the tolerances on pilot data. Use a held pose to verify sign and scale and a moving target to measure synchronization error under motion.

The upstream stack provides MuJoCo training, control daemons and IPC. Nano System One already documents telemetry and bounded motion; reuse the relevant adapter patterns after verifying compatibility with the actual robot. [MicroDuck runtime](https://github.com/pollen-robotics/microduck) · [IPC definitions](https://github.com/pollen-robotics/microduck/blob/main/duck-ipc-proto/src/lib.rs) · [Simulation and gait training](https://github.com/pollen-robotics/microduck_rl) · [Nano System One](https://github.com/CLMNTGQ/nano-system-one/blob/main/docs/person-follow.md)

## 6. Confirmatory study and inference

**Pilot.** A proposed 60 diagnostic runs cover two backings × two initial movements × three fixed continuations × five repetitions, in randomized blocks across at least three days. This estimates reset noise, sensor usefulness, time per run and whether response rankings can change. It is an exploratory full-factorial design. Its fixed continuations do not measure an adaptive policy's final performance. Exclude all pilot runs from confirmatory testing. If physical contrast is weak, revise one factor on development pads or stop the physical claim before scaling.

**Freeze before test.** Specify primary contrasts, task tolerances, deadline, controller versions, smallest practically relevant gain, equivalence margin, calibration groups, exclusions, treatment of missing outcomes and sample-size calculation. Split by session and physical specimen before sequence slicing. Lock a held-out test manifest, including held-out goal combinations, independent measures of drift and pre-action support checks. Do not select a favorable goal after the final test.

**Randomized branches.** In matched blocks of initial pose, backing and session, randomize direct, probe-rich and probe-reduced runs. Match goal, time, sensor delays and policy compute limits. Counterbalance the order and log departures from the reset target. Collect both predicted branch values before assignment; assignment comes from the protocol, independent of the model prediction. Evaluate a deployed selector prospectively against the strongest deployable baseline picked on validation, with independent repeats.

**Primary evaluation.** Compare expected success by deadline of the learned selector against that baseline in prespecified task strata. Estimate net-value calibration by comparing mean predicted gain in frozen score bands with randomized success-rate differences and confidence intervals. Check direct and probe probabilities separately via Brier score on the observed randomized branch. Record H3's matched feedback contrast, rates of probing when unnecessary, missed useful probes, terminal pose error and latency. Plot terminal error even for failed trials when measurable. Report practical equivalence with an interval and prespecified margin.

**Uncertainty and power.** The unit is a robot episode. Sessions, reuse of physical specimens and repeated scoring of a trajectory across goals induce dependence. Plan block-aware randomization inference or a hierarchical analysis, with a cluster sensitivity analysis and the number of independent sessions visible. Treat model-seed variability separately. Use pilot discordance, effect size, clustering and failure rate to simulate power and precision for the primary policy comparison and calibration bins. Small gains are expensive: under independent arms near 50% success, detecting a 10 percentage-point difference can take roughly 390 runs per arm for 80% power at two-sided 5%. Matched blocks change that requirement. If affordable hardware trials cannot resolve the effect, report hardware precision as a limitation, rely on high-powered simulation for the general claim and narrow the hardware conclusion.

## 7. Build order, resources and submission gate

Working estimate for one person at 8–10 hours/week, one training GPU, a MicroDuck, an overhead camera, fiducials, interchangeable pads and repeatable access to an arena. The reference calendar is relative to kickoff. A 28-week plan represents roughly 224–280 hours. Robot availability and pilot throughput determine the schedule; dates below are internal targets.

| Weeks | Research output | Engineering delivery and decision |
|---|---|---|
| 1–2 | Prior-art matrix, estimands, exact examples and outcome definition | Exact enumerator, episode schema, recorded firmware/SDK inventory. Verify the learner and scorer see different allowed fields. |
| 3–5 | Characterize repeatability and ordinary-motion information | Synchronized rig, stock gait in MuJoCo, replay, operator stop and 60-run pilot if hardware is available. Determine whether the phenomenon is measurable. |
| 6–9 | Establish a strong non-neural reference and feasible test size | Bayesian ID, fixed policies, direct value model, sample-size simulation, versioned development splits and time-per-reset estimate. Freeze confirmatory protocol. |
| 10–14 | Test H1/H2 in the exact problem and MicroDuck simulation | Stochastic belief model, matched planners, training curves and uncertainty diagnostics. First full figure from held-out simulation. |
| 15–18 | Independent dynamics family, ablations and transfer across goals | Planar pushing adapter, repeated seeds, single-command experiment runner, hardware shadow-mode latency report. |
| 19–23 | Held-out randomized effects and prospective policy comparison | Freeze checkpoints, collect physical episodes over independent days, archive failures. Extend hardware time if the prespecified design requires it. |
| 24–28 | Robustness analyses, paper figures, limitations and artifact audit | Reproduce headline results on a clean environment. Prepare an anonymous submission package, dataset card, costs and hardware reproduction guide. |

**First sprint acceptance test.** One simulated episode and, when hardware is available, one physical episode contain a timestamped first decision, both pre-action predictions (a constant baseline suffices), the executed branch and an independently scored outcome. A paired set replays from a saved simulation state. The exact toy oracle must find zero incremental information value for an uninformative measurement and positive value in a case where informative feedback changes the continuation.

**Submission decision.** Aim for a NeurIPS main-track empirical or methodological paper if the benchmark exposes a consequential failure mode across domains, the value prediction or its limits are explained, and the strongest matched baseline has been tested. If the reusable evaluation protocol and physical data carry the result, assess the Evaluations & Datasets route against that edition's call. A well-supported negative finding can be the central result. A robot demo alone supports an application report. Use the published 2026 guidance as the planning reference; verify the target edition's dates, rules and artifact policy when its call is available. [Main-track reviewer guidance](https://neurips.cc/Conferences/2026/ReviewerGuidelines) · [Evaluations & Datasets](https://neurips.cc/Conferences/2026/CallForEvaluationsDatasets)

**Paper figures.** (1) Exact decision boundary over cost and tolerance. (2) Held-out predicted versus observed net value, with uncertainty, in simulation and on hardware. (3) Net benefit and matched feedback contrast on the same scale. (4) Prospective task success, compute and sample-efficiency trade-offs against classical and learned alternatives. Supply the split manifests, seeds, training commands, weights where licensing permits, raw-to-figure pipeline and anonymized contribution statement alongside the paper.
