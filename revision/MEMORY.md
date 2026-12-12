# Does the order of previous loads matter?

**Phase 3 exploratory amendment 9, before analysis and new collection.** Follow [JEPA plan](JEPA_PLAN.md) lots 0 and 1. No confirmatory test. Retain all previous failures. No neural rollout unless both tasks pass.

## Archive audit and prediction diagnostic

Use stream-fit only. First 48 training trajectories fit, last 16 training trajectories validate. Predict last-window x,y (mm Euclidean RMSE) of the executed continuation, controlling for current gesture, command and pose. Compare pose, pose plus current RMS, then two preceding packets and actions. Exclude first two blocks in all arms. These historical packets are available only at the end of the gesture, so this is not a purchase result. In prefix.npz use the first five ticks only, predict log RMS over remaining 20 ticks. Compare last sample, continuous RMS and ordered samples. Keep original 48/32 split. Apply standardized ridge with alpha 10, fixed fit-only normalization, and paired 95% descriptive percentiles over complete resets. Never join separate resets. No archive has ordered current samples and a long history at a price fork.

## Synthetic memory intervention

Use an external loading fixture on a uniform simulated surface before the approach. This is a deliberately constructed state variable, not a material model identified from hardware. Strong then weak and weak then strong histories both end unloaded, with equal total loading and identical current robot or object state before the approach. The known loads are (1,0.2,0) or (0.2,1,0). At each fixture interval use q ← 0.5 q + 0.5 load, starting from zero. A reset sets q to zero. A long rest of 40 empty intervals leaves less than 10⁻¹¹. Quantize below that to zero. Shared noise and identical initial states across histories, no change of pose. During the approach and each of the three commands q is constant inside a command. At each subsequent command boundary q ← 0.5 q + 0.5 intensity. Use absolute force divided by 5.4 N for push and absolute commanded forward speed divided by 0.27 m/s for walk. This is a command-driven stress proxy, not measured normal force. State modulates push friction by adding 0.08 q, and walking floor solver time constant by adding 0.02 q seconds. These scales are exploratory. Use original push masses, friction pairs, and the original 0.020/0.065 s walking pair. Every step uses the full state update, including prior commands. Time constants in MuJoCo are solver parameters, not measured deformation. Reuse the last setting through the walking hold. Implement reset/rest controls and sample their identical trajectories. No result-based parameter search.

Use new walking development IDs 2026122100–2026122163, split in order 32/32. Pushing 512/512 sensor draws with common noise across histories and masses. Keep prefix packets, price, task geometry, masks, timing and design-only feasibility as before. Use the same reserved grid parity as PREFIX (walking first pair only). Require viability under both histories. No test seeds. Use streams 140–159. Time one reset before scaling.

## Decision benchmark

Fit one common nearest centroid per public condition over both histories. Give the fixture record to all informed policies. Within each history, estimate joint packet and sequence success frequencies on design and score the same nonanticipative policies as PREFIX. Compare with a no-history controller pooling both histories, a direct depth-4 tree and distance threshold conditioned on history, and a dynamic Bayesian reference propagating the known load state, with support-conditioned sequence outcomes and packet likelihoods fitted on design (conditional independence approximation). Give the same downstream actions to the informed buyers. Compare to always wait and buy. Average scenarios equally within condition, then conditions and histories equally. Paired 5,000 reset resamples preserve the two load orders. Report the fraction of terminal sequence outcomes that differ under reversed preloads before any gate, and the zero-memory controls. Retain the one-point screen with positive lower bound over simple baselines on both tasks, positive advantage over direct prediction and over the controller ignoring history. Require the previous decoding, oracle and ceiling checks as well. If the screen fails stop at the reference study.

## Results · 12 December 2026 · stop before neural training

[Archive audit](memory_audit.json) · [Simulation bank](memory.npz) · [Development results by condition](memory.json) · [Retrospective diagnostic](memory_check.json)

### Signal availability

| Data | Available to the predictor | Future outcome | Identifiable contrast |
|---|---|---|---|
| stream-fit | Current pose, log RMS at gesture end (0.30 or 0.50 s), recorded commands and preceding blocks | Mean local x,y over final ten ticks of the 2.20 s block | Executed action only, 16 validation trajectories of 14 usable blocks |
| prefix | First five 20 ms samples, last sample or log RMS | Log RMS over ticks 6–25 | Within-contact prediction on 32 validation resets |
| memory walking | Fixture order, free bit from ticks 1–5, full packet recorded by tick 25 | 4 × 4 × 4 continuations on each floor | Purchase at 0.50 s, commands at 0.50, 0.90 and 1.50 s, hold from 2.10 to 2.60 s |
| memory pushing | Fixture order, free drive acceleration, full packet available by end of 2 s pulse slot | 7 × 7 × 7 continuations per friction | Purchase at 2 s, commands at 2, 4 and 6 s |

All times are simulated, relative to the beginning of the approach or calibration pulse. The free and paid bits use separate standardized centroids. Payment releases the full bit immediately. Waiting releases that same bit at the second or third command, subject to revision rights. No release locks all commands. Time stamps follow the fixed array indices and schedules in [generation](memory_generate.py) and [the fork loop](recovery_generate.py). The approach may itself reveal order. Identical states are imposed **before** the approach. Matching free bits does not match continuous sensor values at purchase.

For the executed command, position RMSE was 17.80 mm with pose, 17.64 with pose and current log RMS and 18.07 with two additional contact blocks. Within a contact, RMSE of the log RMS vector was 0.273 for the last sample, 0.361 for the summary and 0.258 for five ordered samples. The paired descriptive interval for ordered minus last was [−0.033, +0.004]. These are separate ridge diagnostics. Neither identifies a purchase benefit. No raw trajectory joins were made.

### Intervention checks

The orders yield q = 0.175 and 0.275. The walking intervention replaces the proposed deformable patch with a spatially uniform solver setting driven by an external fixture and command history. The pushing intervention changes friction across slots. Neither establishes realistic material memory, spontaneous probing or hardware performance.

- The first walking preflight failed on a hard-coded three-condition reshape. The generator now accepts the number of floor settings and retains the original default. No study bank was produced by the failed preflight. The paired equilibrium preflight took 13.98 s for two full history runs on one reset. No selection of load strength or task parameters followed.
- All 64 paired walking starts matched exactly in position, velocity, actuator state, control, warm start, clock, delay queue, delay generator state and motor variables. Reset and long rest returned exactly matching signals, waypoints and outcomes for both orders on walking ID 2026122100 and both pushing masses. Replay on 2026122100 and 2026122132 matched every stored array. [Integrity code](memory_control.py)
- Reversing the loads flipped terminal success before waypoint filtering in 18.49% of paired walking sequences (17.94% on validation alone). The bank contains 16,384 walking branches, 8,192 pairs. In pushing the flip rates were 2.62% and 1.90% at 0.80 and 1.12 kg. Mean absolute changes in final position were 6.50 and 2.98 mm. These are correlated branches.
- Among reserved centers and tolerances, 4 of 12 walking, 20 of 50 lighter pushing and 13 of 52 heavier pushing scenarios qualified on design. All retained viability on validation. Both supports had disjoint design optima under both histories in 3/4, 13/20 and 13/13 respectively. No further exclusion was applied.
- With identical free bit, support, schedule and start, changing the history reversed the fitted purchase in 234/1,888 walking comparisons, 4,980/159,360 lighter pushing comparisons and 0/104,416 heavier pushing comparisons. Varying the schedule alone changed the decision for 8.01% of walking and 37.02% of pushing contexts. These counts describe the policy. They do not measure gain.

### Does memory help decide when to pay?

The filter propagates the load through the same command-dependent design branches. Given history and sequence, the state is deterministic, so a table indexed by history, support and command sequence suffices. The filter factorizes the packet and outcome likelihoods given support and history and uses the free-bit posterior. The empirical planner estimates their joint frequencies conditional on the free bit. Both receive the complete load order and share downstream policies with the tree, distance and fixed purchase rules. The pooled controller also replans without history. This benchmark compares finite references, with no neural fit or generalization to new materials.

| Validation utility per 100, price 5 | Walk | Push |
|---|---:|---:|
| Never receive the full packet | 59.96 | 69.75 |
| Wait | 58.86 | 77.92 |
| Always buy | 53.59 | 93.20 |
| Distance | 58.86 | 92.59 |
| Direct tree | 58.66 | 93.77 |
| Pooled histories | 58.64 | 95.19 |
| Bayesian filter | 58.99 | 95.23 |
| Empirical planner | 59.00 | 95.23 |

| Planner minus comparator in points, descriptive 95% interval | Walk | Push |
|---|---:|---:|
| Filter | +0.007 [−0.593, +0.637] | 0 [0, 0] |
| Pooled histories | +0.359 [−2.574, +3.252] | +0.039 [+0.039, +0.039] |
| Direct tree | +0.344 [+0.012, +0.696] | +1.456 [+1.331, +1.588] |
| Distance | +0.139 [−0.271, +0.659] | +2.635 [+2.513, +2.763] |

Bootstrap intervals condition on the design bank, fixture, gates and physical settings. Walking has 32 validation starts. Pushing has 512 validation noise draws on two masses. The degenerate intervals reflect constant paired differences over noise draws. No uncertainty over new objects or fits is measured.

Free and full support decoding were 78.91% and 97.66% on walking, 66.41% and 98.58% on lighter pushing, 61.33% and 97.31% on heavier pushing. The support-informed continuation fitted on design scored 59.96% against 60.55% for the fitted constant in walking, a −0.59 point difference [−3.32, +2.15]. Sampling variation can reverse this fitted comparison. It does not imply negative value of perfect information. The corresponding pushing comparison was 100% against 58.75%. Always buying produced 98.20% raw success in pushing before cost. Walking fails the free decoding and oracle criteria. Neither task clears the complete margin and disjointness checks.

### Post hoc diagnostic · fixed inputs and continuations

For each public condition, waypoint, load order, free bit and schedule, sum the realized net payoffs of buying and waiting separately on validation. Choose the larger sum within each observable cell. This uses validation outcomes and is deliberately optimistic. It bounds every purchase rule on this bank that uses those inputs and the same two continuation policies. The per-outcome maximum in the score file (net_upper) is a looser hindsight bound that can see the individual outcome.

| Retrospective check | Walk | Push |
|---|---:|---:|
| Best empirical purchase table per 100 | 59.778 | 95.229 |
| Remaining points over filter | 0.784 | 0.000 |
| Planner and filter disagree | 9.23% | 0.00% |
| Gain from allowing history only at purchase with informed continuations fixed, points | 0.139 | 0.039 |

Brute force over sequence pairs reproduced all 740 informed design choices including ties and locked commands. On this finite bank no new purchase head with those inputs can reach the one-point criterion over the filter. This does not bound continuous traces, new environments or changes to the continuation policy. The external fixture has only two histories and the Bayesian reference can represent both exactly as histories. A subsequent proposal could test whether ordered sensor traces predict **which continuation would fail** beyond the current bit and a lagged linear control. First establish this on development with a comparable continuous-input filter. No change to the primary, price, thresholds or test allocation has been made.

## Reproduce

From the repository root, use the [recovery environment](RECOVERY.md). Metric replay used Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and scikit-learn 1.8.0. All three JSON outputs reproduced byte for byte internally.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
out=$(mktemp -d)
python revision/memory_load.py
for script in memory_audit memory_score memory_check
do
  name=${script%_score}
  python "revision/$script.py" > "$out/$name.json"
  cmp "$out/$name.json" "revision/$name.json"
done
# Optional simulator checks and full regeneration with RL, BAM and WALK set
PYTHONPATH="$BAM:${PYTHONPATH:-}" python revision/memory_control.py "$RL" "$WALK"
bash revision/memory_run.sh "$out/memory.npz"
python - "$out/memory.npz" <<'PY'
import sys
import numpy as np
a,b=np.load(sys.argv[1]),np.load('revision/memory.npz')
assert all(np.array_equal(a[k],b[k]) for k in b.files)
PY
```
