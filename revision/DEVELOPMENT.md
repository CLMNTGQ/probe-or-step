# Does paying for the signal help? Does changing the motion help?

**Exploratory simulation · 12 December 2026.** The two questions give different answers in this bank. The measurement is useful at fixed motion. A faster approach loses success on soft ground even when the controller knows the support. Neither observation establishes that switch stability predicts measurement value on unseen starts.

[Design and amendments](protocol.md) · [Full results](approach.json) · [Motion screen](match.json)

## Matched outcomes on new MuJoCo starts

The first 32 starts set the rules for the final 32 development starts. Each start is replayed on firm and soft ground. An observation contains four RMS features over the initial 0.5 s, computed from angular velocity and joint speed. No terminal pose enters that observation. Both branches have the same continuation deadline and 16 velocity choices. The target is turn25 sustained over ten final samples within 1 cm and 10 degrees.

| Comparison | Ordinary policy | Paid policy before cost | Paired difference in points, 95% interval | Net difference at price 0.01 / 0.40, points |
|---|---:|---:|---:|---:|
| A1 · buy the packet, same motion | 37.50% | 76.56% | +39.06 [31.25, 45.31] | +38.06 / −0.94 |
| A1 · purchased packet lost 10% of the time | 37.50% | 72.66% | +35.16 [28.13, 40.78] | +34.16 / −4.84 |
| A2 · faster motion, native packets | 76.56% | 53.13% | −23.44 [−37.50, −9.38] | −24.44 / −63.44 |
| A2 · faster motion, imposed 60% / 10% loss | 53.13% | 52.03% | −1.09 [−13.59, 11.41] | −2.09 / −41.09 |

The four intervals use 10,000 paired percentile resamples of reset IDs, averaging the two supports per reset. They condition on the fitted policies and integrate imposed packet loss analytically. They do not measure training uncertainty or control familywise error. Prices are illustrative penalties in success units. The high-price A1 interval crosses zero after subtracting the price. All values use a balanced prior for this screen.

### A1 · Access to a measurement

With identical motion, the fitted blind rule succeeded on 24 of 64 paired ground conditions and the packet rule on 49. The best constant chosen retrospectively on validation scored 28, which explains the difference between the fitted blind policy and the mechanical screen. The 39.06-point effect concerns access to existing proprioception at the fork. A deployed robot may already have this signal at negligible marginal cost.

### A2 · Motion choice

Design oracle success was 78.13%, 53.13% and 1.56% at 0.20, 0.23 and 0.26 m/s respectively. The closest alternative already missed the intended mechanical match on design. Its validation comparison remains a diagnostic. At 0.23 m/s the mean paired endpoint separation was 2.93 mm. Validation support-aware success dropped from 87.50% to 81.25% on firm ground and from 78.13% to 25% on soft ground. The mean gap was 29.69 points, beyond the five-point limit. This finite-menu oracle maximizes empirical support-specific performance over continuations. It does not isolate a universal physical limit.

### A · What remains unidentified

With native feedback, A2 has zero extra switches across 64 bootstrap fits on 32 common starts. With imposed losses it has 17 unstable and zero stable switches. A1 with reliable packets has 104 unstable and 1,029 stable switches. Its estimated improvement in squared prediction error is 0.000450, below the proposed 0.0025 meaningful effect. With 10% loss only two unstable cells remain. Repeated cells share starts. Do not use the apparent high power of this sparse design to authorize a test. Neither A1 nor the earlier pushing pilot resolves the joint movement question.

### B · Selection pipeline check

Each of eight pools has eight bootstrap tables fitted to the same 16 starts. The next 16 starts select models and also contributed to the A2 speed choice. The last 32 starts evaluate the selected policies on common sampled priors, costs, support and packet losses. The target representation is the standardized mean terminal pose over ten samples. The tracking match uses ordinary planar RMSE. All candidates passed that match. Both rules share the fitted decoder and continuation reader. The model forecasts each first action's success with and without feedback.

Selection by value-change error won in four pools, lost in two and tied in two against standardized pose error. Mean net reward difference was +0.00451. The small shared bank, mechanically unmatched approaches and table-based models preclude a conclusion about learned representations or JEPA. No secondary hypothesis test was run.

## Reproduce from the repository root

Use the pinned dependencies and RL, WALK, BAM paths described in protocol.md. Both commands below read only development archives. The first also checks revealing and uninformative synthetic control cases.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python revision/approach_score.py > /tmp/approach-check.json
cmp /tmp/approach-check.json revision/approach.json
python revision/match.py > /tmp/match-check.json
cmp /tmp/match-check.json revision/match.json
```

Regenerate into a temporary directory, preserving shard order.

```sh
export PYTHONPATH="$BAM:${PYTHONPATH:-}"
out=$(mktemp -d)
for i in 0 1 2 3 4 5 6 7
do
  python revision/approach.py "$RL" "$WALK" "$i" 8 > "$out/a$i" || exit 1
  python revision/match.py "$RL" "$WALK" "$i" 8 design > "$out/m$i" || exit 1
done
cat "$out"/a? | gzip -n -9 | cmp - revision/approach.jsonl.gz
cat "$out"/m? | gzip -n -9 | cmp - revision/match.jsonl.gz
```

## Final local screen · Amendment 3

New design starts, with no reuse of the previous validation resets. The baseline at 0.20 m/s achieved 82.81% support-aware success. A candidate had to be at least 1 mm away on average at the first fork and within five success points of the baseline.

| Speed (m/s) | Mean separation (mm) | Support-aware success | Decision |
|---|---:|---:|---|
| 0.18 | 1.836 | 59.38% | Success gap too large |
| 0.19 | 0.942 | 70.31% | Both criteria missed |
| 0.21 | 0.961 | 82.81% | Separation too small |
| 0.22 | 1.897 | 79.69% | Advance alone |

Reproduce the independent validation after the design screen, using the same shell variables.

```sh
python revision/matched_score.py > /tmp/matched-check.json
cmp /tmp/matched-check.json revision/matched.json
for i in 0 1 2 3 4 5 6 7
do
  python revision/match.py "$RL" "$WALK" "$i" 8 validation > "$out/v$i" || exit 1
done
cat "$out"/v? | gzip -n -9 | cmp - revision/matched_validation.jsonl.gz
```

### Independent development validation · [full results](matched.json)

The motion pair retained 1.882 mm separation. Its oracle gap rose from 3.125 points on design to **9.375 points** on validation. Both achieved 87.5% on firm ground. On soft ground the ordinary approach achieved 81.25% and the faster one 62.50%. The faster approach's oracle gain over its best constant continuation was 9.375 points, short of the ten-point gate. These are separate failures despite the equal numerical gaps.

| Channel | Fitted ordinary / faster success | Faster minus ordinary in points, paired 95% interval before cost | Net at 0.01 / 0.40, points |
|---|---:|---:|---:|
| Native | 84.38 / 75.00% | −9.38 [−21.88, 1.56] | −10.38 / −49.38 |
| Imposed 60% / 10% loss | 60.00 / 74.06% | +14.06 [3.75, 24.06] | +13.06 / −25.94 |

Ordinary native decoding reached 100%. The direction changes under differential packet loss, which grants the faster motion more reliable sensing by construction. This is a useful stress test. It does not show that the motion itself improved sensing.

With imposed losses there were 101 unstable and 97 stable switch cells among 2,048 shared fit × start combinations. Adding stability **increased** average squared prediction error by 0.000213. The native channel had one unstable and 46 stable cells and increased error by 0.00000734. These pilot signs do not support the proposed A advantage. Neither channel meets the design requirements. At eight fits and 512 starts the centered pilot rejected a null shift in 12.00% of intermittent and 14.05% of native resamples against a nominal 5%. Discard the apparent power as a basis for sizing. Sparse cells and only 32 validation starts limit this simulation. Recalibrate inference on independent development banks before proposing sample sizes.

**Decision.** Stop the velocity search. Preserve A2 as a failed matching study. A1 identifies the value of access to an existing packet under an explicit price. A future study could ask whether a controller can decide when to purchase that packet across both tasks, with the same physical trajectory in each arm. That changes the primary claim and requires approval. No test, freeze or registration.
