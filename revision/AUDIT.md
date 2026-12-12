# Phase 1 · What the archives establish

Baseline [30fc84e](https://github.com/CLMNTGQ/probe-or-step/commit/30fc84eca3a39ec48fb4bf0fb73cf411869cd30a), 28-page manuscript. All empirical claims here concern simulation. The diagnostics below are retrospective. The status column in [claims.csv](claims.csv) describes the original comparison.

The strongest numerical result about anticipated roll feedback is still inconclusive. The primary JEPA contrast is **+0.002727 per block** with a paired 95% interval **[−0.011365, +0.015429]**. Even the sign changes across fits. The extra movements are sensitive to numerical planning choices. The two results answer different questions.

## 1. Selector failures in §6

**Verdict — method limitation in continuation ranking.** The source of the learned ranking error is not uniquely identified. The archived action and success columns are internally consistent.

| Same two familiar supports | 60 ticks | 80 ticks | Pivot choices at 80 ticks |
|---|---:|---:|---:|
| Direct, §5 resets 4000–4031 | 19/64 | 64/64 | 0 |
| Direct, §6 resets 6000–6031 | 18/64 | 64/64 | 0 |
| Latent, §6 | 16/64 | 0/64 | 62 |
| Observation, §6 | 0/64 | 1/64 | 0 |
| Latent with residuals, §6 | 34/64 | 0/64 | 60 |
| Bayesian, §6 | 62/64 | 64/64 | 0 |

Each denominator combines two supports on 32 starts. Pair within cohort. The 19/64 comparator comes from a different cohort.

The direct policy uses continuation index 1 on all 64 long cases. On the very same direct branch the latent reader chose index 3 on 55, index 4 on eight and index 0 once. It never chose 1. Its pivot continuations also scored zero. The observation predictor always walked but chose index 1 only once. The short observation reader also missed index 1 in every direct case. This localizes an immediate failure even when choosing the initial movement correctly. Replacing the first decision alone cannot fix it.

In experiments/world_model/latent_prediction.py the reader fits measured terminal states from eight labelled starts and scores imagined terminal states at deployment. The §7 intervention freezes the encoders on a **different cohort**, 7000–7031. Changing only the post-movement reader's training domain raises long latent success from 0 to 33/64. Changing only the first reader leaves 0/64. Matching both yields 24/64. Observation prediction reaches 44/64 with both matched. These controls support a readout mismatch but cannot identify its share of the original failure. The Bayesian label budget was 32 starts. Do not infer architectural superiority.

[Decision checks](decisions.py) verify the selected outcome against the recorded branch, the first choice against its scores and consistency across overlapping action keys. Only 1,382 distinct outcomes are exposed by the union of §6 decision logs across all three supports, schedules and noise conditions. The full 1,920-trajectory tensor and all post-fork logits are unavailable. A shared upstream labelling problem cannot be ruled out.

## 2. Saturated memory in §14.1

**Verdict — method limitation for selective forgetting. The training mechanism causing saturation remains undetermined.** At block five, the recorded coefficient is the weight of the new packet. Only the very first update is hard-coded to one. The learned sigmoid receives the current embedding and its absolute discrepancy from memory. Training minimizes pose prediction error without a switch label or a direct cost for discarding history.

| Cohort and prediction target | Stable mean | Changed mean | Stable > .99 | Changed > .99 |
|---|---:|---:|---:|---:|
| 29000–29023, same reset | .999991 | .999999 | 24/24 | 24/24 |
| 30000–30023, same reset | .999963 | .999994 | 24/24 | 24/24 |
| 30000–30023, independent reset | .972874 | .994937 | 17/24 | 22/24 |

On the first cohort even the minimum stable weight was .999879. This is not a mean driven by a few resets. An independent target weakens saturation, especially under stable contact. The statement “over 99% even when stable” does not extend to the mean of that third row.

In experiments/two_timescale/duck.py, the original training input and pose target share the reset. This rewards encoding transient reset-specific details. A separate target draw within support removes that deterministic pairing. On identical evaluation resets changing the target lowers adaptive error by 7.263 cm [5.653, 8.798]. The independent adaptive model remains +0.180 cm [−0.636, 1.000] from independent latest. A latest-only model improves too. Thus better control does not demonstrate selective forgetting. One fit, isolated training versus continuous use, and missing gate logits and training tensors prevent attribution to a single cause. [Replay](replay.py) reaggregates every archived robot record and checks both summary dictionaries exactly.

## 3. Resolution and interpolation in §§15–16

**Verdict — method limitation due to discretization.** The nearest-node planner projects the transitioned posterior onto one lattice node. Small changes can cross a cell boundary and change future value discontinuously. Simplex interpolation uses a weighted combination of neighbouring nodes. The full and blind forecasts can then rank gestures differently even with unchanged inputs, rewards and model parameters.

| JEPA fit | Nearest, original priors | Interpolated, original priors | Intersection | Interpolated, live priors |
|---|---:|---:|---:|---:|
| 11 | 42 | 2 | 2 | 3 |
| 29 | 38 | 0 | 0 | 0 |
| 47 | 19 | 5 | 4 | 3 |
| All | 99 | 7 | 6 | 6 |

An event means full selects roll and blind selects walk at the **same** prior. On the original priors, 93 events disappear and one appears. The six retained events and six live events have different definitions. This is a change of interpolation rule at spacing 1/12. The separate §15 linear model varies spacing. Its archived event sets have 15, 8 and 7 events at 1/12, 1/24 and 1/36, with 15, 4 and 5 original events retained. Retention is not monotone. These latter intersections are set arithmetic only, as the isolated fitting bank for §15 is absent.

The independent planner in [replay.py](replay.py) reads channel and reward arrays directly from each frozen JEPA checkpoint without unpickling. It reconstructs both nearest-node score vectors at all 1,152 original fit/start/block positions, checks interpolation weights reconstruct the transitioned belief, and recovers the published intersections independently of the totals in controls.json. This isolates the numerical change without generating new trajectories. The 144 archived interpolated runs give −0.002513 [−0.008269, +0.003083] per block.

In the 99 selected replays erasing the observation changes the immediate continuation once. First divergence occurs one block later in 50 cases and two later in 20. The remaining 28 never diverge within the observed window. Retention gained +0.0407 [−0.0822, +0.1923] over at most six blocks, averaging events within each of 24 resets. Selection on the original planner prevents extrapolation to all decisions.

## Other discrepancies and limits

- **§14, line 1009.** The archived replacement gate is 0.594502151, which rounds to 0.595 at three decimals. The manuscript prints 0.594. The unrounded contrast 0.186466992 rounds to the printed 0.186. No effect estimate was changed.
- **§15, lines 1175–1176.** The first block using the new support has 20 rolls versus 19 matched stable rolls. The reported 16 versus 15 are correct one block later. The switch is applied before the action at index t. Distinguish exposure at t from the first decision after receiving feedback at t+1.
- **§7, §11, §12.** The example C/D pose errors lack the two original 65 ms trajectories. Mean load curves do not determine the mean of individual RMS differences. The full development grid behind the two reversal candidates is absent. These are unresolved rather than contradicted.
- **Pushing and timing studies.** Archived summaries support several contrasts algebraically. For example, averaging the fit utilities gives a recurrent gain of 0.308013 and subtracting early from total scores gives a late adaptive advantage of 0.207600. Neither operation reconstructs episode-level uncertainty. A saved interval is not a new bootstrap. No missing outcomes were imputed.

## Evidence map and reproduction

[Ledger](claims.csv) entries group closely linked numerical assertions, repeat claims when they recur in the abstract or discussion and include all 32 printed heatmap cells. The unit is a claim group, not a count of independent tests. Section and line numbers refer to the baseline TeX. Layout coordinates, axis ticks, bibliographic years, identifiers and pure equation indices are excluded. Plotted curves without numerical labels were not digitized. The audit checks numerical claims, not the entire rendering pipeline.

| Code | Entries | Verified | Evidence |
|---|---:|---|---|
| R | 152 | yes | Recomputed from archived rows, simulation summaries at the individual reset level, frozen planner arrays, or direct arithmetic on the specified analytical model |
| D | 73 | yes | Design or implementation checked only, including planned trajectory counts |
| T | 7 | yes | Definition or analytical identity checked manually |
| A | 34 | no | Derived or cross-checked from aggregate inputs, without full independent replication |
| S | 37 | no | Reported summary available but independent episode-level verification missing |
| U | 3 | no | Insufficient source detail |
| X | 2 | no | Rounding or time-index discrepancy |

The 232 yes entries therefore include 80 design and mathematical checks. A yes does not establish a successful retraining or independent replication. This ledger conservatively labels an empirical comparison confirmatory only where an earlier repository plan identifies it. Git chronology supports precedence over the posted results, not proof of the time of first data access. Original confirmatory comparisons include secondary endpoints and are not uniformly corrected for multiplicity. Exploratory is the fallback for development, diagnostics, undocumented timing and mathematical examples. Historical plans include cbef1ab, 47690f3, 72d259c, 6a6b20b, b426feb, 2450042, a5d1709, e1decc2, 2197fbd, fe97242, 4d1c1b1, 01244fe, 4187d56, aadf5fa and f3a023f. The geometry design appears alongside its results, so its label is exploratory.

From the repository root at this audit commit, use Python 3.12.16 with NumPy 2.3.5 and SciPy 1.17.0.

```sh
python3.12 -m venv .audit
.audit/bin/python -m pip install numpy==2.3.5 scipy==1.17.0
.audit/bin/python -I revision/check.py
```

The audit ran in a new venv with system site packages disabled, populated from local copies of the installed numerical packages and native libraries. No clean-container or external package installation claim is made. Input files were fetched at the pinned commit and checked against Git object IDs. [Input hashes](inputs.json) pin the baseline. [Numerical snapshot](evidence.json) contains the separate decision, replay and aggregate outputs. The checker compares computations to that snapshot and validates ledger structure. The comparison to manuscript text is a human-readable mapping, not an automatic semantic test. The scripts use selected functions from the pinned project, including the original Bayesian scorer and robot aggregation. These parts are recomputations with shared code.

In decisions output, paired-decision arrays give successes, pivot count, predicted gain, measured gain with interval, successes by 20/65/40 ms, 40 ms gain and direct action counts. Latent and observation arrays give successes, pivot count, direct and pivot successes and both action histograms. Reader arrays order fits as observed/observed, observed/predicted, predicted/observed and predicted/predicted. In replay output matched triples give original, interpolated and shared counts. Event IDs use zero-based blocks. Utilities and rates are unrounded. Primary intervals resample paired resets within three schedule strata after averaging fits, conditional on the trained models.
