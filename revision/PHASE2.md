# When Is an Exploratory Step Worth Taking?

## Phase 2 · Three possible contributions

**Decision pending.** These are competing research directions. All interpretations of the existing simulations are exploratory. No thesis, endpoint, threshold or new test has been selected.

[Annotated bibliography](READING.md) · [40 source records](references.csv) · [Phase 1 evidence](AUDIT.md) · [Exact calculation](grid_example.py)

### What the literature rules out

The broad claim that an action can both move a robot and teach it something is classical dual control [3–5]. Choosing a measurement for its effect on future actions is already explicit in task-oriented sensing [15]. Learning which properties matter and deciding when to stop exploring are central to Poke and Strike [23]. Nor is it new that approximating a belief value or changing the planner can change behavior [7–11, 40].

A narrower question remains useful to a designer. **When a learned planner selects a probe, what evidence would justify paying for its measurement on the next deployment?** A movement can help mechanically. A measurement can help after the movement. Its anticipated availability can change the movement. Each statement requires different evidence.

| Option | One-sentence thesis to test | What a positive result would change |
|---|---|---|
| A · Attribution | In simulated walking and pushing, checking whether an information-driven action switch survives planner refinement predicts the benefit of retaining its measurement better than counting switches alone. | Require a numerical check before interpreting probe frequency as evidence for a sensing mechanism. |
| B · World models | Among predictive models with comparable ordinary tracking accuracy, accuracy in predicting how a missing observation changes future action values better predicts the return from selective probing than latent prediction error does. | Select a model for the decisions it supports under altered feedback, including when a simpler Bayesian model wins. |
| C · Timing | After hidden contact changes, a controller that accounts for how long new information will remain useful achieves higher net return than one that probes from change probability alone. | Use the remaining opportunities to act on a measurement when scheduling a probe. |

### A · Can the planner create apparent demand for information?

**Closest work.** Lovejoy [7] and Hauskrecht [8] address belief approximation, Bellemare et al. [11] address decision margins, Laouar et al. [12] consider when to ignore observations during planning, and Yin et al. [40] study planner contributions to world-model evaluation. The candidate contribution is a paired test of whether a switch attributed to a future observation both survives numerical refinement and predicts a useful measurement. Neither interpolation nor the action-gap argument is itself a contribution.

**Evidence so far.** In §16, the full and blind planners disagree in the direction of an extra roll 99 times. At the same beliefs, interpolation yields seven such events, six shared. Another six arise under live interpolation on newly visited beliefs. Only one of the original 99 measurements changes the immediate continuation when erased. Fifty first divergences occur one block later. The primary return contrast remains compatible with effects of either sign. No prospective evidence yet shows that the six surviving events are more useful. A switch may be a genuine response of the implemented approximate planner even when an exact solver would reject the probe.

**Discriminating experiment.** Hold model, cost, horizon, state and candidate actions fixed. Recompute the full and blind decisions with a reference solver on a tractable subproblem, then with independently refined approximations. Replay measurement retention and erasure for switches, non-switches and ordinary movements. Evaluate the additional predictive value of stability on unseen starts across both tasks. Include a setting where the signal changes beliefs but cannot change the optimal continuation, and one where it can reverse that continuation. A comparison restricted to selected rolls cannot estimate population value.

**What would refute it.** If unstable switches predict the same or greater measured benefit, or stability adds no useful predictive information on the second task, the general thesis fails. An uncertain estimate leaves it open. Solver agreement alone never proves that a measurement helped.

#### A minimal example where the exact answer is known

This is a constructed illustration of a known approximation risk, independent of the robot results. Let the hidden state be binary, with prior probability 0.49 of state one. At the final decision a safe action pays 0.8 in either state and a risky action pays one only in state one. Thus the optimal continuation value is V(b) = max(0.8, b).

A probe costs 0.05 and leaves the physical state unchanged. Its two equally likely outcomes give posterior beliefs 0.47 and 0.51. These are valid Bayes updates, as verified with rational arithmetic in [grid_example.py](grid_example.py). Acting directly preserves the prior. In the blind forecast the probe also preserves the prior while incurring its cost.

| Evaluation of future value | Direct | Probe with forecast, net | Difference | Blind difference |
|---|---:|---:|---:|---:|
| Exact | 0.800 | 0.750 | −0.050 | −0.050 |
| Nearest endpoint on {0, 1} | 0.800 | 0.850 | +0.050 | −0.050 |
| Linear interpolation on {0, 1} | 0.898 | 0.848 | −0.050 | −0.050 |
| Nearest node at spacing 0.01 | 0.800 | 0.750 | −0.050 | −0.050 |

The safe action remains optimal after either observation. Coarse projection rounds 0.51 to one, manufacturing a profitable-looking switch. Linear interpolation gets the difference right here while overstating both levels. This example does not identify which MicroDuck events are errors. Reproduce with `python3 -I revision/grid_example.py` from the repository root.

For a fixed belief, define the family margin as the best probe score minus the best ordinary score. If each action value is within ε of its reference, each family maximum is also within ε, so the margin error is at most 2ε. To certify a positive full margin and a negative blind margin, the estimated full margin must exceed twice its error bound and the estimated blind margin must be below minus twice its own bound. This is a sufficient condition. Differences between successive grids are not certified error bounds. When bounds are unavailable, report empirical sensitivity and leave unresolved cases unclassified.

### B · Which world model is useful for deciding to test?

**Closest work.** Value equivalence [35] already links representations to Bellman updates. Task-optimal exploration [19, 20], action entropy [15] and DREAM [17] already prioritize decision-relevant information. JEPA and visual planners [37–39] supply predictive architectures. The candidate contribution is a transfer test for the *difference* between decisions under two observation channels when standard model-selection measures agree.

**Evidence so far.** The §16 final-window readout errors are 6.81 mm for JEPA and 6.75 mm for direct prediction, with an interval spanning zero for their difference. This does not establish equivalence. JEPA trails the direct and labelled controllers in closed-loop utility. The §7 reader intervention also shows that a continuation failure can originate downstream of an encoder. The existing JEPA predicts windows to 2.2 seconds. A separate belief planner extends the decision horizon to 13.2 seconds.

**Discriminating experiment.** Use matched continuation menus and training labels. On development data, compare predictors by their ability to estimate the change in each action's return when its observation becomes unavailable. On separate tasks or regimes, compare the models selected by this rule against those selected by prediction quality. Include direct, latent without rollout and Bayesian references. Use the same planner and vary the reader independently. Define comparable tracking accuracy in advance. Raw latent MSE is comparable only within a common target representation and scale. For unlike architectures use a common physical readout. Avoid treating many starts of a single model as many independent model comparisons.

**What would refute it.** A model selected by ordinary prediction matches or exceeds the intervention-based selection across tasks, or the apparent advantage disappears after matching the reader and numerical solver. The existing three JEPA fits are insufficient for a general model-ranking claim.

### C · Does the controller still have time to use the information?

**Closest work.** Sequential decision analysis [1, 2], optimal sensing [13–15], adaptation [27, 28], change detection [29, 30], and task-conditioned recalibration [25] already cover much of the premise. The candidate contribution is to isolate the interaction between persistence of a hidden property and time until a consequential control decision, with ordinary motion serving as a competing sensor.

**Evidence so far.** The constructed release example predicts that information loses value with delay under imperfect retention. In pushing, late utility improves over fixed smoothing after replacement. In walking, an independent prediction target improves even the latest-only model. A near-saturated gate is weak evidence of change detection. A useful memory does not by itself establish useful probing.

**Discriminating experiment.** Cross support persistence and time to the next decision that requires different continuations. Keep the current posterior, signal quality, immediate mechanics and price matched. Include both no-change and frequent-change regimes. Compare a change-triggered controller, a history-only adaptation policy and a controller that forecasts the remaining value of the signal. Measure false alarms separately from task utility. Ensure the timing-aware comparison has no privileged knowledge of future switches.

**What would refute it.** Under verified differences in oracle information value, the timing-aware controller fails to improve net utility over change-triggered sensing or its advantage depends on seeing the future switch schedule. If the oracle never prefers a probe, the environment cannot discriminate these mechanisms.

## Closest comparisons

| Prior work | What it establishes or studies | What this project would have to add |
|---|---|---|
| Raiffa and Schlaifer, Howard [1–2] | Value of experimentation depends on consequences. | Compare two physical first movements, each informative and each consuming time. |
| Feldbaum, Bar-Shalom and Tse, Klenske and Hennig [3–5] | Active adaptation and control-dependent information. | Isolate forecast-induced decisions and returns from executing feedback on identical motions. |
| Lovejoy, Hauskrecht, Pineau et al. [7–9] | Approximate belief planning and its limits. | Test whether solver-dependent action changes corrupt a behavioral inference. |
| Laouar et al. [12] | Conditional use of observations to allocate planning computation. | Measure the physical cost and benefit of a motion selected under that forecast. |
| Krale et al., Greigarn et al. [14–15] | Measurement choice and uncertainty about future actions. | Keep mechanics fixed during erasure and account for information in ordinary actions. |
| Wagenmaker et al., Liang et al. [19, 20, 22] | Task-directed identification and control performance. | Test a decision during execution at a shared deadline instead of assuming a separate identification phase. |
| Aoyama et al. [23] | Exploration guided by policy sensitivity with an uncertainty-based stopping rule. | Include the option of immediate informative motion and determine whether the probe would still be chosen without anticipated sensing. |
| SPI-Active, GAUGE, TAPNAV [24–26] | Legged calibration, planner-conditioned trials and physical tactile probing. | Compare task return to identification gain on the same starts. Keep claims restricted to simulation. |
| UP-OSI, RMA, Bayesian change detection [27–30] | Adaptation from experience and inference about changes. | Estimate the incremental benefit of actively acquiring a new sample after accounting for passive evidence. |
| Value equivalence, TD-MPC [35–36] | Model utility depends on downstream planning. | Test model ranking under changed observation channels with matched solver and readout. |
| V-JEPA 2, DINO-WM, Yin et al. [38–40] | Latent planning and dependence of reported performance on search. | Audit whether an apparent motive for action persists across solvers and predicts measured feedback benefit. |

## Three contrasts to keep distinct

For a fixed initial history, let P and D denote a probe and an ordinary motion. Let U(a, keep) and U(a, erase) denote expected net return after forcing a, retaining or dropping only its designated measurement, then resuming the same controller. Pose, clock and future routine sensing remain available. Let aF and aB be the first actions selected by the full and blind forecasts on the same history.

- **Measurement use** is U(P, keep) − U(P, erase). Erase the measurement before any update to memory, including caches and recurrent states.
- **Incremental feedback benefit** is the preceding difference minus [U(D, keep) − U(D, erase)]. The two gestures can both teach the controller something.
- **Anticipation benefit** is U(aF, keep) − U(aB, keep). Both executions use actual feedback. To isolate one choice, restore the same downstream policy after that choice. A whole-route comparison that repeatedly changes planning estimates a different policy effect.

A difference between erased branches still contains pose information and elapsed time. Calling it pure mechanics would require stronger controls. These contrasts describe behavior of specified controllers and do not establish subjective intent.

## Search scope and evidence quality

Targeted review on 12 December 2026 for the repository at 30fc84e. Search families included value of information, dual control, POMDP interpolation and action gaps, costly measurements, action entropy, task-driven system identification, legged adaptation, change points, latent prediction and planner attribution. Screening used original papers, proceedings, publisher abstracts, indexed author abstracts and the decision-theory book's preface. [Source records](references.csv) give authors, year, exact title, link, reading depth and relevance. Some preprint years precede venue publication. Items 25, 26 and 40 were accessible through indexed arXiv abstracts only. Treat them as leads requiring full-text comparison before a priority claim. No exhaustive or systematic review is claimed.

**STOP.** Select A, B or C before protocol design. No choice is recorded here. The existing JEPA goal-transfer plan tests context adaptation and cannot silently become the primary anticipation test.
