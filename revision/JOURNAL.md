# Revision journal

## 2026-12-12 · Phase 1 · Archive audit

Started from 30fc84eca3a39ec48fb4bf0fb73cf411869cd30a on revision/phase-1-audit. The manuscript, PDF, experiment code, archived results and visibility are unchanged. No new test, training run or seed allocation. The later JEPA transfer protocol remains untouched.

[Audit and reproduction commands](AUDIT.md) · [Claim ledger](claims.csv) · [Evidence](evidence.json) · [Seeds](SEEDS.md) · [Scorecard](SCORECARD.md)

The ledger has 308 entries. 152 were numerically recomputed and 80 checked as design or mathematical statements. Of 76 marked no, 71 have aggregate support only, three lack sufficient detail and two need a rounding or timing clarification. The primary JEPA effect remains unresolved. The selector fails at continuation ranking, the robot gate saturates even without change, and six of 99 original events survive interpolation. The physical pilot is an allocation only.

**STOP after phase 1.** Deliver the audit. No thesis selection, literature review, new protocol or experiments in this phase.

## 2026-12-12 · Phase 2 · Literature and thesis options

[Three candidate theses and comparison](PHASE2.md) · [Annotated reading list](READING.md) · [40 source records](references.csv)

Prior work substantially narrows the claim. Task-directed probing, exploration stopping and solver sensitivity already have precedents. The options concern attribution under planner refinement, world model selection under altered feedback, and the timing of information use after changes. A deterministic two-state example demonstrates an apparent probe preference caused by nearest-node projection. It is an illustration, not new robot evidence. No fresh data, selected thesis, protocol freeze or manuscript edit.

**STOP for human selection of A, B or C.**

## 2026-12-12 · Phase 3 · Development checkpoint

The user chose A as primary and B as secondary. [Draft and development findings](protocol.md) record the initial screen, the separate dense-menu amendment and the failed gates. [Original and pushing scores](pilot.json) and [dense scores](dense.json) are exploratory. A new [MuJoCo bank](dense.jsonl.gz) contains 4,096 trajectories across 64 development resets. Only intermittent pushing clears the gates. The dense walk removes the direct ceiling but the pivot is still dominated on average. Neither walking pilot yields the switches needed for power. No joint sample size, no B result and no score increase. The manuscript and prior archives are unchanged.

**STOP for design review.** Do not freeze, commit, register or run a test. No test seeds chosen.

## 2026-12-12 · Phase 3 · A1 + A2 + B development

Human approval covered development. [Evidence, limitations and commands](DEVELOPMENT.md) cover 13,312 new MuJoCo branches across 128 development starts. The 96 branches for the first start also replayed byte for byte. All three scoring outputs matched on repeated runs. A1 gained 39.06 points before cost at fixed motion. Both A2 comparisons missed the mechanical match on validation. The final pair's apparent benefit requires differential packet loss. Stability failed to improve pilot prediction on that pair and null calibration failed. B exercised a physical-state proxy only. No score increase.

**STOP.** No further velocity search, protocol freeze, test, manuscript change, commit or push. A change to a measurement-purchase primary requires human choice.

## 2026-12-12 · Phase 3 · A1 recentered on measurement purchase

Human approval selected the measurement question. [A1 draft and evidence](A1.md) compare a prior-dependent Bayesian purchase threshold with a calibrated price-only rule. Both pilots gain about 1.6 points. The [ideal binary example](packet_limit.py) gives 1.5625 points without learning. This limits novelty. The 16 × 8 conditional power design needs a final rehearsal. B has no neural result. A2 remains exploratory. No score increase.

**STOP for review.** No freeze, test, manuscript edit, commit or push.

## 2026-12-12 · Phase 3 · Same signal across action sets

[Development study](MENUS.md) paired 120 walking and 21 pushing action sets, with 4,096 additional walking branches, 512 new pushing contexts and 128 one-step neural fits. The extremes differ sharply in measurement value. Average Bayesian gains over information gain calibrated per pair are about 0.016 points on each task. Only one pushing pair met the viability screen. B shows no clear walking benefit and cannot be estimated under the pushing matching rule. Keep A1 intact. No freeze, test, manuscript edit, commit or push.

## 2026-12-12 · Phase 3 · Direction approved

The user approved [early versus delayed access](WORLD_MODEL_PROPOSAL.md), the first two development experiments and a branch push. Preserve all earlier exploratory failures. The new comparison with and without latent rollouts remains a proposal for a later protocol. No confirmatory freeze or release.

## 2026-12-12 · Phase 3 · Immediate versus delayed delivery

[Two development experiments](TIMING.md) used 4,608 new MuJoCo branches and two simulated pushing modes. Delaying the same packet changes the optimal purchase decision across the selected pushing cases. On walking all nine viable conditions favor buying on design and the predicted ordering reverses on validation. The planner ties always buying in walking and gains 0.78 points over distance on pushing. Exhaustive checks pass on all 130 conditions. No neural training, confirmatory freeze, held-out test or change to the article. The authorized publication of development commits on a revision branch leaves repository visibility unchanged.

**STOP for review.** Current evidence fails the two-task discrimination requirement.

## 2026-12-12 · Phase 3 · Three-command recovery screen

At the user's request the five revision commits through cb2ce22 were advanced onto main without rewriting history. [Recovery results](RECOVERY.md) cover 96 new simulation resets and 18,432 walking branches. Revision rights reverse purchase decisions in both tasks. Against the distance comparator, the fitted planner loses 0.46 points on walking and gains 0.48 on pushing. A post hoc diagnostic places the remaining margin below one point on this finite bank at fixed downstream policies and inputs. No neural training, new test, manuscript change or freeze.

**STOP for review.** Preserve this failed discrimination screen. Further research would need a different source of variation or a different decision problem.

## 2026-12-12 · Phase 3 · Per-contact information

User authorized the [roadmap](ROADMAP.md). [Lots 1 and 2](PREFIX.md) added 6,144 walking branches and new analytic pushing noise. The planner ties the Bayesian filter on pushing and gains just 0.18 points over distance on walking. In 23/100 additional walking permutations the shuffled control matches or exceeds the real-bit score. Neither task meets the complete screen. No score increase.

**STOP for review before lot 3.** No neural training, confirmatory freeze, test or manuscript edit.

## 2026-12-12 · Phase 3 · Load history in simulation

Applied [JEPA lots 0 and 1](JEPA_PLAN.md). [Archive diagnostics and synthetic memory](MEMORY.md) include 64 development resets and 16,384 walking branches. An initial two-floor reshape failed before collection and was fixed. The load order changes outcomes, yet the planner gains 0.007 points over the filter in walking and zero in pushing. A post hoc empirical ceiling with fixed downstream plans leaves 0.784 and zero points over the filter. All 740 enumeration checks passed.

**STOP before lot 2.** No new neural model, test allocation, freeze, manuscript change or increase in ratings.

## 2026-12-12 · Phase 3 · Forecasting the loss of a correction

The user approved a separate development diagnostic on action consequences, recoverability and dynamics transfer. [Results and controls](CONSEQUENCES.md) cover 40 small neural fits, 6,144 replayed and 8,192 fresh walking branches. The JEPA-style rollout passes the original pushing screen but loses to a post hoc physics grid. On shifted walking floors it succeeds in 9.38% of cases against 54.69% for a fixed sequence. The failure occurs at different command stages. Retain the failed walking comparison and both discrete and continuous physics results.

**STOP for review.** No purchase-model training, test allocation, freeze, manuscript change or higher score.

## 2026-12-12 · Phase 3 · One feedback update

The user approved adapting the state after the first command. [Paired suffix comparison](FEEDBACK.md) reconstructs all ten original predictors and reuses the inspected development banks. Under shift the error update changes walking success by −3.44 points and pushing by +2.17. Neither clears the feedback criteria. The pushing grid with privileged physics gains 3.39 points from the same observation. [Additional diagnostics](feedback_check.json) record rescues, spoiled successes and within-setting rankings.

**STOP for review.** No new task, primary, freeze, test collection, manuscript edit or score increase.

## 2026-12-12 · Phase 3 · Keep, correct or probe

Approved development follow-up. [Three counterfactual branches](BRANCHES.md) added 14,336 walking continuations and 40 selector fits. Under shift the JEPA-style selector trails the training-best constant by 7.89 points on walking and 3.95 on pushing. A post hoc pushing control using exact physics gains 2.71 net points from a fixed extra pulse, while hiding its packet gives −4.84. Fixed-policy gains change sign across settings. Neither selective probing nor a JEPA advantage is established. Original results and the roundoff check are documented.

**STOP for review.** No new primary, test allocation, freeze, manuscript change or higher score.

## 2026-12-12 · Phase 3 · Hybrid pulse prediction

[Amendment 13](HYBRID.md) failed the planned pushing criterion. Fresh noise on four reused objects supports paying for one fixed pulse under known physics. The auxiliary JEPA loss showed no clear advantage. Post hoc, most of the wider grid's gain at calibrated exterior settings came from continuation commands. The number of hypotheses also increased. The local refit matched archived arrays and summaries.

**STOP for review.** No walking extension, new test, change to A1, freeze, manuscript edit or score increase.

## 2026-12-13 · Phase 3 · Online adaptation

User approved the development follow-up. [Plan recorded before generation](https://github.com/CLMNTGQ/probe-or-step/commit/1c4308671a0f429565f8181ca6434d09130d16bb) · [Findings](ADAPT.md) · [Tables](ADAPT_TABLES.md) · [Post hoc replay](ADAPT_AUDIT.md).

On 48 new physical pairs, two unfamiliar simulated laws and five paired fits, adaptive JEPA gained 1.45 points over adaptive analytical Bayes in the pooled comparison. The 0.23-point contrast against the same model without the embedding loss remains unresolved. The mismatch score barely discriminated the new laws. The directional control exposes identical early observations but often a common feasible plan under privileged state knowledge. The two-law advancement criterion failed. Archive regeneration matched the summaries, tables and figure. A separate local refit matched all five sets of arrays and the scored JSON.

**STOP for review.** No walking extension, test allocation, protocol freeze, new primary, manuscript changes or score increase.

## 2026-12-13 · Phase 3 · Does the measurement justify the movement?

The user approved the pivot to decision-relevant uncertainty and continuation of the study. [Plan before generation](https://github.com/CLMNTGQ/probe-or-step/commit/8455d82668083c8ea3221dacf3843e054d7fefa9) · [Interpretation and proof](FORK.md) · [Tables](FORK_TABLES.md) · [Context ledger](fork_contexts.csv)

Resumed the completed pushing fits and walking shards, then finished scoring both tasks. All 20 fits reproduced. Sensor permission changes refusal to purchase for the privileged planner in 1/64 walking and 37/512 pushing contexts. Even perfect revelation permits only 3 and 41 such switches. Rollout minus local Bayes is −2.50 and −2.11 net points. Keeping the Bayesian continuation and changing just the movement rule gives −5.31 points on pushing. The paired upper bound and worked example were developed as diagnostics, without changing any originally scored outcome. All original numerical fields matched after adding diagnostics.

**STOP for review.** Both development screens failed. No new primary, freeze, test allocation, manuscript change, hardware claim or rating increase.

## 2026-12-14 · Phase 3 · Plan for a minimum of 4/5 on each criterion

The user requested a plan. [Milestones](PLAN_4.md) · [Evidence requirements](SCORECARD.md#minimum-standard-for-the-next-review) · [Prior work](RECOVERY_PRIOR.md) · [Analytical design note](RECOVERY_WINDOW.md).

The design note derives a tolerance interval for the previously specified paired planner. A standard-library check compared the formulas against 1,620 fixed-motion cases and 102,400 signed choices. These are constructed arithmetic checks. They use no robot data or random streams. A counterexample separates the privileged switch rate from that of a planner with hidden context. No score increase.

**STOP for review.** No new task bank, training, test allocation, change to A1, thesis selection, protocol freeze, manuscript change or external release. Next proposed work is a full-text comparison and feasibility check before further neural fitting.

## 2026-12-14 · Phase 3 · Applying the feasibility plan

The user requested execution. [Design before the sweep](https://github.com/CLMNTGQ/probe-or-step/commit/d91d5f31c11b329c960aa61432b902c5b0f9f0b9) · [Prior comparison](WINDOW_PRIOR.md) · [Report and replay](WINDOW.md) · [Tables](WINDOW_TABLES.md) · [Scorecard](SCORECARD.md).

On previously exposed development data, 69,120 original validation masks and 576 signed decision pairs matched. Two calculations agreed across 149,741 distinct task/split/radius entries. At the original goals 1/64 and 37/512 refusals became purchases under the specified paired planner. At any shared tolerance, perfect revelation reaches at most 4/64 in walking. Both original screens failed. A public four-neighbor rule gained −0.08 and +0.69 net points. Six archived outputs replayed byte for byte twice. Priority remains open. No rating increase.

**STOP for review.** [One prospective command calibration study and static checks](WINDOW_NEXT.md) are ready for discussion. No new bank, neural fitting, primary change, protocol freeze, test allocation, manuscript change or external release. No independent review yet.

## 2026-12-16 · Phase 3 · Command calibration

The user requested continuation. [Design before collection](https://github.com/CLMNTGQ/probe-or-step/commit/2ffbac9c3f9a4e075eab2ed2e081fd676f23a8d5) · [Results and controls](CALIBRATION.md) · [Tables](CALIBRATION_TABLES.md). The fine menus include 31,104 walking branches and 419,328 pushing outcomes. The paired planner switches on 0/32 walking starts on both grids and 88/256 and 91/256 pushing objects. Both tasks fail the full screen. All five outputs matched on archive replay. Public direct state conditioning is post hoc and does not replace the failed fixed-plan comparison.

**STOP for review.** Preserve A1. No transfer training, primary change, test allocation, protocol freeze, manuscript change or rating increase.

## 2026-12-21 · Companion papers and decision records

The requested [joint plan](../nextstep.md), [architecture decisions](../ADR/README.md) and [AI decisions](../AIDR/README.md) separate forecast fidelity, measurement purchase and movement selection. The two manuscripts now use the same local LaTeX style and reciprocal links. Study numbers indicate reading order. The [prior manuscript](https://github.com/CLMNTGQ/probe-or-step/blob/4a4796e710e795c8fb3599c0a7a5bb3cfc6e6acb/paper/main.pdf) retains its original layout. The new reading note identifies the later failed screen. The abstract, scientific sections, equations, figures and references are preserved.

The development review remains open. A1 is still the draft primary. The proposed forecast interface and correction-time diagnostic remain proposals. No data collection, training, test allocation, protocol freeze, score changes or external release accompanied this documentation work.

## 2026-12-21 · Development 1B · Time for a correction

The user requested 1A and 1B. The [prospective 1B amendment](https://github.com/CLMNTGQ/probe-or-step/commit/a4834d7204675f4ffcef6c89688f279773b25aa3) was recorded after reproducing the five original files. The [companion projection audit](https://github.com/CLMNTGQ/Physical-JEPA/blob/6ac6cec4adcc26e63da463faf4e7f34fdce43f10/research/projection-audit.md) uses its own earlier bank. No forecast or target trajectory entered this planner.

[Results](correction_window.md) · [Corrections by start](correction_masks.csv) · [Replay](correction_data.md) · [Decision](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0022-keep-measurement-purchase-separate-from-a-longer-turn.md). Reused the 64 calibration starts. The 82,944 walking branches include the original 31,104 outcomes. Fixed an indexing error in archive validation and reran collection. Original outcomes and 128 uninterrupted boundary replays agree exactly. Eight additional uninterrupted case checks document the two disjoint starts. The mask-based check verified 1,280 validation decisions across dependent comparisons. Six tables and the geometry figure matched on replay. The pushing control is analytic and unchanged.

With free waiting, the paired planner switches on 0/32 under the original duration and 1/32 or 2/32 with the extension. The four-neighbor rule gains zero at 1.3 s. The literal zero-opportunity stopping rule is not met. The prior two-task failure stands.

**Review before 2B.** Retain A1. No selector training, test allocation, protocol freeze, manuscript change, rating increase, external release or further timing search.

## 2026-12-21 · Development benchmark · Pre-action calibration

The requested paper revision keeps the [historical studies](../paper/appendix.md) and their failed comparisons. [A1](A1.md) remains its own draft primary. The shared [design](https://github.com/CLMNTGQ/probe-or-step/commit/c84a85ab2effe4be432a15f3c1e5901ae7c41bec) preceded the sweep. The [code and results](https://github.com/CLMNTGQ/probe-or-step/commit/7a82020850a7d457ff0770d370a6ea7042393637) reuse 16 lookup families and 32 evaluation families with two reset draws. The exact toy passed all 180 rational cases. The new integrated experiment is development only. No Study 01 forecast entered the lookup.

At the five-point fee, mean predicted and observed gains were −7.19 and −7.61 points. The arc beat forward in 62/144 settings and the fitted fixed command in 0/144. No joint candidate qualified across 576 cells. In the [post hoc coarsening check](../sweep/results/coarsening.csv), removing regime dependence from the first gain estimate changed zero of 720 choices at that price. It increased mean absolute error. This check is descriptive. All older pilot failures remain visible.

Both repositories reproduce the same physical and joint tables. The Study 02 wrapper independently reproduced families 256 and 351. Three manuscript views use family 320 and verify the two sensor packets. References were checked against the [primary records](../sweep/REFERENCES.md). See the [decision and remaining work](../nextstep.md).

**Stop before confirmation.** No primary change, test allocation, transfer training, registration, hardware exercise, external submission or rating increase.

## 2026-12-22 · Floor identity and the correction boundary

The requested development follow-up replayed the frozen two-tile archive and all original scores. The [post hoc audit](decision_boundary.md) found disjoint successful corrections in 88 of 46,080 dependent comparisons after the arc and one after forward motion. Of 84 arc rows affected on either reset, four were affected on both. At five points, 61 of 62 goal-averaged advantages over forward remain with both packets masked. The only reversal trails the fitted uninterrupted command by 21.875 points.

[ADR-0016](../ADR/0016-isolate-the-packet-at-the-correction-boundary.md) separates the prospective 50 + 70 interface from the historical 60 + 20 collector. All 65,536 binary outcome pairs and the time-cutoff controls passed. These checks used archived or constructed data. The 50 + 70 decision policy has not been evaluated on a new robot bank. No change to A1, test allocation, registration, transfer training, hardware trial or score.

## 2026-12-22 · Cycle 02 · Robustness of floor-specific corrections

The [design](radius_design.md) preceded the new interval calculation on exposed families 320–351. The [historical audit](decision_boundary.md) had already established four repeated arc opportunities at 10 mm. [The new check](radius_robustness.md) finds a fixed successful suffix per world across both draws in two of those four. None of the four survives the entire ±0.5 mm band. Even allowing every finite radius, one common radius covers at most 10 of 5,760 arc rows under the persistent-pair criterion.

The original four radii and all five goals remain in the tables. No use of new simulator outcomes, fitting, confirmation, change to A1 or score increase. The next decision experiment still depends on simulator acceptance.

## 2026-12-23 · Which information could change a correction?

The [four-state comparison](reveal.md) uses all five goals and all archived two-tile launches. Even with both labels the largest goal-averaged arc gain is 2.8125 points. A perfect binary message covers 320 of 329 extra successful states. Nine rows disprove exact sufficiency. At a single goal, 23 cells cross five points, so the negative goal-averaged result cannot be applied to every task. See [AIDR-0024](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0024-measure-what-a-correction-message-can-change.md).

The manuscript now presents the two-draw sensitivity and this oracle comparison as exploratory limitations. A1, original outcomes, stopping rules, seed exclusions and the scorecard remain unchanged. No confirmation, transfer, neural training or hardware trial.

## 2026-12-23 · From perfect messages to a sensor-based switch

The [packet design](packet_design.md) followed the privileged calculation. One pair selected on other families and one nearest packet at the fork yielded [76 improvements and 82 harmful switches](packet.md) after the arc. The first selector gains over forward while losing to the fitted uninterrupted command at every tested price. The manuscript distinguishes this rule from the historical classifier and preserves the earlier primary. No new families, model transfer, hardware, formal registration or score change.

## 2026-12-26 · Cycle 04 · What changes the initial choice?

Reproduced the draft [switch experiment](switch_design.md) and its [all-pairs audit](switch_audit.md) on the same exposed two-tile bank. A fixed ridge rescued 136 failures and spoiled 66 successes after the arc. Relative displacement RMSE increased from 3.604 to 4.283 mm. The [floor-matching diagnostic](attribution_design.md) found a small conditional effect. The intended physical claim stops.

The [two-prefix ceiling](ceiling.md) motivated a [separate post hoc policy comparison](menu_design.md) with the fitted uninterrupted command available at the initial choice. At five points, the [three-option policy](switch.md) gained 2.055 points over the fitted free option. Masking the arc packet at fixed choices cost 0.067 points. Every selected arc still beat its free alternative without the reading, and all 68 arcs targeted the same goal. See [AIDR-0025](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0025-separate-correction-from-first-choice.md) and [verification](../sweep/verify_switch.sh). No new families, hardware, transferred model, score change or amendment to A1.

### Engineering limitation · legacy motor mapping

The independent [two-tile check](../sweep/MOTOR-AUDIT.md) matched the 16 sampled reference trajectories. Their packets and endpoints changed under the DOF correction. All decision tables above remain tied to the legacy mapping. Revalidate on a complete corrected bank before carrying over physical interpretations.

## 2026-12-27 · Can a different price make the reading decisive?

The [grid replay](break_even.md) and [continuous interval audit](price_intervals.md) use the same historical menu and families. No query has a shared fee within 0–10 points meeting both packet controls in both blocks. Two qualify in the pooled data alone, with neither selected. One selected interval survives outside this range on one target. The separate perfect-floor diagnostic exceeds five points in both blocks on one different query. Keep the menu fixed under [AIDR-0026](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0026-test-intervals-at-fixed-motion.md).

The new 50 + 70 branch underwent synthetic packet-access checks only. All evidence on decision value comes from the earlier 60 + 20 archive and remains conditional on that motor implementation. No new simulation, neural training, random streams, confirmation, model transfer, hardware, manuscript or A1 change.

## 2026-12-27 · Can a correction remain optimal when its score changes?

The [independent engineering audit](resolution.md) recovered all 180 pairs of public success masks from 144 held traces. In 22 of the 60 paired-support contexts the sets changed. The best common-command score changed in nine. At least one correction remained optimal at both resolutions in every context, including 28 where all corrections failed. Perfect identity at this fixed launch adds zero points throughout. This retrospective calculation used one exposed engineering start and no learned selector. The new [boundary and fee tests](../sweep/test_resolution.py) use synthetic controls. Keep the paid decision, forecast exchange and confirmation on hold. No new families, A1 change or manuscript revision.

### Relevance of INTACT and SADL

The [companion review](https://github.com/CLMNTGQ/Physical-JEPA/blob/main/research/intact-sadl.md) examines two ways to improve a world model for control. Action prediction from a visual goal and encoder regularization do not isolate the value of the reading. Retain the same first movement and reveal, mask or shuffle only its sensor packet. Charge once. Report all-fail and all-success ties separately. A common optimal correction can exist even when every continuation fails. Keep the best free and uninterrupted controls. No model or decision interface changed.

## 2026-12-28 · Where do useful corrections disappear?

The [channel diagnostic](channels.md) replays the original archived binary decoder independently of the later ridge study. Of 46,080 paired launch and query comparisons after the arc, 88 need different successful corrections. The packets differ in 77, the decoded bits in 31 and the actions in 21. Nine pairs succeed in both worlds. At five points, an evaluator with launch and family identity gains more than the fee in 38/720 queries in both blocks. Floor identity alone does so in zero. The actual arc packet beats both fixed-motion controls after this fee in zero. One ten-point decision changes under the movement charge on a single goal. The reading alone cannot repay that fee there. Keep [AIDR-0027](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0027-separate-launch-floor-and-packet.md) separate from the 50 + 70 engineering replay and A1. No new starts, training, primary change or confirmation.

## 2026-12-28 · Is the packet useful at a fixed floor?

In the [conditional swaps](launch.md), the archived arc rule solves both starts in 0/203 launch conflicts on the same floor. The first stored readings already differ in all 203. In 188 the difference precedes contact with the far tile. A post hoc coverage check limits even a perfect binary assignment to 30/203 under the fixed lookup. All 70 five-point arc wins survive either within-family permutation separately. Keep [AIDR-0027](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0027-separate-launch-floor-and-packet.md). This archive lacks a pre-movement observation. No pre-action sensing claim, new policy, training, fresh family, A1 change, confirmation or transfer.

## 2026-12-28 · Correction capacity on exposed cases

The [complete subset comparison](menu-capacity.md) enumerates 255 nonempty menus per query after the binary-rule analysis. At perfect information, the historical arc choices cover 30/203 same-floor launch conflicts, the best two per query 124/203 and the best three 184/203. The five-point oracle ceiling is 38/720 queries even with all eight actions. Preserve the actual zero resolutions, historical motor limitation, paid-information hold and frozen choices. An independent set-based implementation verified all 1,440 records. No selection, policy fit, new trajectories or change to the manuscript.

## 2026-12-28 · Does the last sample add a useful distinction?

The [fixed timing design](increment-design.md) varies sensor access while preserving the original 1,200 ms movement and saved choices. The [archive replay](increment.md) finds 159 recoveries and 52 losses after the last arc reading. Relative to exact histories through 1,000 ms, the conditional exchange and the optimal common-choice comparison both give zero gain in every query and block. Only 66 of 4,608 arc states belong to histories split by that sample. For the longer comparison from 800 ms, six queries beat the early rule by more than five points across blocks and none beat the conditional exchange at this fee. No observation before movement is available. Keep [AIDR-0027](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0027-separate-launch-floor-and-packet.md), the legacy motor limitation and the payment hold. No new starts, training, selection, A1 change, confirmation or transfer.

## 2026-12-28 · Transfer of correction sets

The [fitting-only selection check](menu-transfer.md) retains all ties from the original 16 fitting families. Of 38 arc queries above five points with all corrections and perfect state information, three actions retain 32 for every fitting tie and 36 for at least one. All 38 concern a single goal. No action table has been exported. Keep the two saved actions, separate the value of measurements from movement, and retain the independent study and simulator holds.

## 2026-12-29 · Does a noisy displacement bit pay on the controlled guide?

The [prespecified development calculation](../fixtures/DESIGN.md) used two known candidate worlds, a free 40 ms bit, an optional 100 ms bit and 25 velocity corrections. The [results](../fixtures/README.md) give 10/24 stiffness wins and 0/24 relaxation wins over the best free launch and conditional exchange at equal prior and five points. No level passes both goals at all masses. Relaxation already has perfect free success in 23/24 contexts. All 9,600 goal labels and all 144 five-point decisions survive step refinement. This is a controlled bound under known mechanics. No new robot observations, fit, change of A1, transfer or confirmation.

## 2026-12-29 · Value of changing the first movement

[Controlled guide](../active_test/README.md) · [AIDR 30](../AIDR/0030-retain-free-launch-ties.md)

Recounting all ties preserves ten stiffness purchases but removes any necessity to change motion. In the new threshold panel a blind plan attains the perfect-information bound in every primary context. Stop this branch. No A1 use, robot experiment, transfer or manuscript revision.

## 2026-12-29 · Cycle 22 sensor review

[Single-bit audit](../measurement22/README.md) checks 90 distinct physical pairs without duplicating goals. The 100 ms reading can distinguish the hidden spring more reliably than the 40 ms reading. Perfect information still has no marginal decision value at the primary setting. Keep A1, learned selection, transfer and both manuscripts unchanged.

## 2026-12-30 · Cycle 23 decision feasibility

The [archive audit](../headroom23/README.md) covers 78 nominal full-menu contexts. A shared correction exists in 58. In nine no launch can reach the goal in both worlds even with separate corrections. In the remaining 11 stiffness contexts, one launch maximizes the displacement gap at both observation times among launches with conflicting successful corrections. Under the original independent midpoint bits this excludes a need to change launch at every prior and nonnegative common fee. At equal prior and five points, 11 contexts allow enough perfect-information gain and ten justify the actual purchase. Retain [AIDR 31](../AIDR/0031-bound-sensing-before-changing-motion.md). No new dynamics, seeds, training, A1 change, robot claim, transfer or manuscript revision.

## 2026-12-30 · Decision register review

The [decision history](../docs/decision-history.md) links earlier entries to their current scope. See the [experiment notes](experiment-notes.md) for individual tests. The draft A1, failed screens, exposure ledger and evidence remain unchanged.
