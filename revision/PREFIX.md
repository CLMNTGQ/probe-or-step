# Does an inexpensive contact trace support selective measurement?

**Exploratory development, before collection.** Follow [the roadmap](ROADMAP.md), lots 1–2. Preserve the recovery benchmark's three commands, gate grid, terminal definition, price 0.05, two delays, four revision masks and balanced supports. No test or neural fit. The intervention prices early processing of a packet already acquired. No real latency or hardware measurements.

- Push first. The free input is noisy longitudinal drive acceleration during the calibration pulse. The paid input adds stopping distance and coast acceleration after the object stops, before command one. Draw 512 design and 512 new validation noise vectors, shared between masses, with the original sensor noise. Mass is public and friction hidden.
- Walking. Recover all 25 raw supervisory signal samples for the original 48 recovery design resets and verify the archived RMS. Free input is log RMS over the first five ticks (100 ms), paid over all 25 (500 ms). Use fresh validation resets 2026122000–2026122031 for the original contact pairs. Keep the existing 3–6 substep lag for the first 16, use a 4–6 substep lag for the remaining 16 as an additional shift. Report strata separately. No future samples beyond the purchase fork. Reserve development streams 120–139. Do not tune the signal based on its decoding accuracy.
- Fit binary nearest standardized centroid decoders separately on design only. At a given public physics condition, group design branches by free bit. Estimate joint frequencies of packet bit and sequence outcomes within group. Use exact nonanticipative enumeration as in recovery. If a group is absent fall back to the full design bank. The same continuation plans serve all purchase rules. The planner uses transferable position and terminal trajectories from the design bank, not new calibration on a withheld objective. This is a finite empirical dynamics reference. It knows neither true validation state nor hidden support.
- Split by public physics and waypoint index in grid order, counting centers from zero. Reserve odd centers for the first physics condition and even centers for the second. Both tolerances stay together. The unrestricted case is calibration only. Include every reserved case viable on design (at least 20% attainable on each support). Report retention. Use only complementary goals for calibration of the purchase rules. This tests unseen combinations of familiar factors. Historical development has examined this grid. No claim of blind task discovery.
- Compare the planner with always buy, wait, distance threshold per condition and schedule, a direct tree regressor of paired gain (depth 4, minimum leaf 8 rows, fixed seed), and a Bayesian filter using the fitted free-bit likelihood and support-specific design dynamics and packet likelihood under conditional independence. Give all the same free bit and public features. Compare with the null, permuted free bit (within public physics, shuffling whole observations across starts and supports), and an advance preview of the full bit as controls. Controls replan downstream. Report their net values separately. The preview is privileged.
- Aggregate equally over schedules and design-qualified reserved gates within each physical variant, then equally across variants. Pair supports and all variants by reset. Report 5,000 descriptive bootstrap resamples of reset IDs conditional on fitting data. Require a gain of at least one net point and a positive lower bound over every simple reference, including the physical filter, and a positive gain over direct prediction on both tasks before moving on. Check ceiling, support decoding and the margin for information. No changes after the screen.

## Results · stop before neural training

[Scores by condition and waypoint](prefix.json) · [Raw walking prefixes and validation outcomes](prefix.npz) · [Scoring code](prefix_score.py) · [Permutation sensitivity](prefix_check.json)

The early signal identifies support above chance but fails to establish incremental utility against the strongest simple controls on both tasks. All figures below are exploratory simulation results. Expected net utility is success minus 0.05 when buying, multiplied by 100. The references share the same continuation policies, with only the purchase decision changing. The null, shuffled and preview controls also refit the continuation plans with their own inputs.

| Rule | Walk | Push |
|---|---:|---:|
| Always wait | 71.83 | 79.07 |
| Always buy | 69.61 | 93.72 |
| Distance by free bit and schedule | 72.23 | 94.72 |
| Direct tree | 70.71 | 95.21 |
| Bayesian filter | 71.07 | 95.79 |
| Empirical planner | 72.41 | 95.79 |
| Planner without free bit | 68.69 | 95.79 |
| Planner with shuffled bit | 74.06 | 95.79 |
| Privileged full bit in advance | 71.44 | 98.72 |

| Paired planner advantage in points, descriptive 95% interval | Walk | Push |
|---|---:|---:|
| Over distance | +0.18 [−1.04, 1.42] | +1.07 [1.00, 1.14] |
| Over direct prediction | +1.70 [0.61, 2.80] | +0.58 [0.54, 0.62] |
| Over filter | +1.34 [0.13, 2.66] | 0.00 [0.00, 0.00] |
| Over waiting | +0.59 [−1.96, 3.14] | +16.72 [15.09, 18.42] |

### Lot 1 · Signal integrity

All 48 design RMS packets reproduced from the recovered sensor histories. The new walking archive adds 32 validation resets × 3 contact settings × 64 sequences, or 6,144 branches. The 25 ticks of four-channel proprioception precede all three supervisory decisions. The first five ticks supply the free signal. For pushing, the drive acceleration is generated analytically during the first pulse and is also part of the full observation. No benchmark measured hardware latency. The cost is hypothetical.

| Condition | Free decoding | Full decoding | Calibration / reserved viable cases |
|---|---:|---:|---:|
| Walking, 0.065 s | 87.50% | 100% | 5 / 4 |
| Walking, 0.050 s | 81.25% | 100% | 5 / 4 |
| Pushing, 0.80 kg | 66.21% | 99.12% | 24 / 21 |
| Pushing, 1.12 kg | 63.96% | 97.95% | 18 / 17 |

All reserved cases remained viable on validation. Walking misses the under-75% free decoding screen. Full access approaches perfect classification on both tasks. The design-fitted support-only rule scored 71.29% on walking versus 64.06% for precommitment with the free bit, a gap of only 7.23 points. Pushing scored 100% versus 72.33% respectively. The support rule lacks individual motion history and is not an upper bound on a contact-conditioned policy. Likewise the full-bit preview replaces the prefix rather than supplementing it. Small design groups and altered continuation choices can make these controls worse than the ordinary planner. The stored hindsight column lets each realized outcome choose its better branch and cannot be deployed.

### Lot 2 · Transfer and limitations

Both the contact planner and the Bayesian approximation use replayed design trajectories scored against the announced waypoint. The former conditions joint success and packet counts on the cheap bit. The latter uses support frequencies conditional on the bit, then assumes packet and sequence success are conditionally independent given support. Neither sees validation support labels at decision time. The tree fits grouped design gains weighted by cell counts, using the same public geometry, delay, revision flags and free bit. Calibration rules have no labels for the reserved objective combinations. This tests access to a reusable outcome model against a small direct learner. It does not isolate a latent rollout or prove superiority to a stronger direct network.

Pushing gives identical average utility with the real bit, no bit, the shuffled bit and the filter. The gain against distance cannot be credited to contact-specific evidence. On walking the nominal planner drops from 85.72 to 59.10 points between the original and changed lag cohorts. They are different sets of 16 resets, so this is not a causal lag effect. Distance scores 86.39 and 58.07 respectively. The principal bootstrap is conditional on the pooled validation bank, two known physical variants and a fixed training bank. It does not measure transfer uncertainty across new robots or families.

**Post hoc diagnostic.** The original shuffled walking control outscored the planner. On 100 additional permutations of both design and validation bits with reoptimization, mean utility was 70.99 with a central 95% range [67.61, 74.50]. In 23 of 100 shuffles utility reached or exceeded 72.41. This sensitivity check is not a formal p-value. Keep the original result. No input, price, objective or threshold was retuned.

**Decision.** Neither task clears the complete screen. Preserve this failure and stop before lot 3. A next question for review is whether contact history predicts outcomes within a support class after controlling for the current mechanical state. Such a diagnostic would separate support recognition from prediction of future motion before spending more compute.

## Reproduce

From the repository root with the recovery environment:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
out=$(mktemp -d)
python revision/prefix_push.py
python revision/prefix_score.py > "$out/scores.json"
cmp "$out/scores.json" revision/prefix.json
python revision/prefix_check.py > "$out/check.json"
cmp "$out/check.json" revision/prefix_check.json
# Optional MuJoCo replay with RL, BAM and WALK set as for recovery
bash revision/prefix_run.sh "$out/prefix.npz"
python - "$out/prefix.npz" <<'PY'
import sys
import numpy as np
a,b=np.load(sys.argv[1]),np.load('revision/prefix.npz')
assert all(np.array_equal(a[k],b[k]) for k in b.files)
PY
```

The archive's trace axis concatenates 48 historical design starts and 32 fresh validation starts. The other arrays contain only fresh starts. See recovery.npz for design sequence summaries. Analytic pulse noise is regenerated deterministically.

The score file reproduced byte for byte. Fresh executions for 2026122000 and 2026122016 reproduced the prefix and all 384 branch summaries exactly. This is an internal check.
