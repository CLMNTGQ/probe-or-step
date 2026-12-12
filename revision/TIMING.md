# The same packet, one decision later

**Phase 3 development only · 12 December 2026.** The user approved the direction and branch push. No freeze. Written before the new simulation bank. Revisit the old assumptions only on development. No training of a neural predictor here.

## Two pilot questions

1. Does earlier delivery improve the best attainable success over delivery after one command? Also compare delayed delivery with no packet.
2. With the same prior, same present physics, same price and same measurement, does the answer change when the future task changes? Inspect the first decision's impact separately from the whole value of the packet.

## Simulation bank

Use development resets 2026121800–2026121863, split in order into 32 design and 32 validation. Use the same initial motion and features as A1. After 25 ticks of 0.20 m/s MicroDuck motion, branch twice, 40 ticks each, over dense command indices 0,1,4,5,6,9 and then hold for 25 ticks. Each reset includes both contact settings. Include all 36 sequences. Score sustained turn25, 1 cm, 10 degrees. Cross the terminal task with no passage constraint and with first-decision longitudinal waypoint centers from 0 to 12 cm every 1 cm at tolerances 1 and 2 cm. For pushing use the same calibration pulse, friction settings and noise as A1. Two ordinary pulses, all 49 ordered pairs, same 13 cm goal and 4.5 cm tolerance. Use no gate and first-decision cumulative position centers from −0.10 to 0.40 m every 0.01 m, at tolerances 0.025 and 0.05 m. Use 512 design and 512 validation noise draws. No later sensor update at the supervisory level other than the original packet. The walking policy retains its usual low-level loop. In both tasks a gate checks position at the end of the first command. It adds a success constraint, never a collision or a force.

A1 excludes previously used seeds. Reserve the existing development namespace streams 100–109 for this pilot. Balance the two supports at prior 0.5. Keep all starts, including falls and impossible passages. Charge 0.05 for immediate access, zero for receiving the identical packet before command two. Report the full price range analytically by giving break-even gains. No comparison across different horizons.

## Decision and screening

Fit a binary nearest standardized centroid on design data only. Enumerate policies maximizing empirical success, using joint frequencies of decoded packet and actual sequence outcomes. Immediate delivery allows both commands to depend on the packet. Delayed delivery forces the first command to be shared and permits a different second command. Never receiving the packet requires a fixed sequence. The support-aware reference can choose a sequence for each support. This is exact for each empirical bank under this restricted information structure. No per-reset hindsight. Validate design-selected policies unchanged. Report independently reoptimized validation maxima only as optimistic diagnostics. No assumption of monotonicity for transferred policies.

A design gate is viable when each support has at least one sequence succeeding on ≥20% of design starts. Choose the largest and smallest design immediate-minus-delayed value among viable gates, breaking ties in grid order. If no eligible gate, report failure. Compare those same gates on validation. A reversal requires a positive and a negative net benefit at the common price, and both gates still viable. Use paired 95% descriptive percentiles over reset IDs (5,000 draws), preserving support and branch pairing. Show every gate, counts and the unconstrained case. Compare equal-weight net utility on design-viable gates to one global decision and to a simple threshold on absolute waypoint-to-goal distance (fit both directions on design, no-gate handled separately). Treat the policy that can optimize over validation as a diagnostic only. A successful reversal is insufficient by itself to justify neural training. Require clear incremental value against the simple rule in both tasks and examine the old discrimination gates before considering the next step.

## Results · exploratory simulation

**The early packet matters in both tasks. Only pushing shows a change in the best purchase decision at the proposed price.** On MicroDuck, always paying ties the fitted planner on every viable design condition. This screen does not justify a new neural training campaign.

[All conditions, policies and estimates](timing.json) · [Scoring](timing_score.py) · [Exhaustive check](timing_check.py) · [New MuJoCo bank](timing.jsonl.gz)

### 1. What is lost by waiting?

Validation success of the policies chosen on design. Each row uses the same initial physical state, packet and terminal task under all delivery schedules. The final column subtracts five points from immediate success and compares with waiting. Brackets give paired descriptive 95% intervals conditional on the fitted policies.

| Task and first-command constraint | Immediate | After one command | Never | Net advantage of early delivery, points |
|---|---:|---:|---:|---:|
| Walk, unrestricted | 82.81% | 51.56% | 43.75% | +26.25 [16.87, 35.63] |
| Walk, 6 ± 1 cm | 82.81% | 68.75% | 45.31% | +9.06 [−3.44, 21.56] |
| Walk, 7 ± 1 cm | 79.69% | 48.44% | 48.44% | +26.25 [18.44, 34.06] |
| Push, unrestricted | 99.02% | 99.02% | 50.00% | −5.00 [−5.00, −5.00] |
| Push, 8 ± 2.5 cm | 99.02% | 50.00% | 50.00% | +44.02 [43.34, 44.61] |

In the unrestricted push the controller can leave the object alone on the first decision, then choose command 0 or 2 on receipt of the packet. With the passage constraint, the early policy chooses sequences (0,0) and (1,1) for the two decoded states. The delayed policy cannot differentiate the first command and settles on (0,0) for both signals. The same packet has moved from being useful at the second decision to being useful at the first. The break-even early price moves from zero to 0.4902 for these fitted policies. This is a scored positional constraint, not a physical obstacle.

### 2. Can the reference predict where to pay?

The gate identifiers below refer to the full JSON record. The high and low design predictions were selected before validation scoring. The grid includes the unrestricted case. Starts are paired across conditions. No pooling of conditions as independent samples.

| Diagnostic | Walk | Push |
|---|---:|---:|
| Viable on design and still viable on validation | 9/27 | 45/103 |
| High / low design IDs | 13 / 15 | 37 / 0 |
| Validation gross gain, high minus low in points | −17.19 [−31.25, −3.13] | +49.02 [48.34, 49.61] |
| Early purchase decisions | 9/9 | 24/45 |
| Mean net utility × 100, fitted planner | 74.69 | 96.36 |
| Always buy | 74.69 | 94.02 |
| Always wait | 52.95 | 72.88 |
| Fitted distance rule | 74.69 | 95.58 |
| Planner advantage over distance, points | 0.00 | +0.78 |

On walking, the design ordering **reversed** on validation. The predicted largest benefit became smaller than the predicted smallest. Transfer of fitted commands also matters. Without a gate, reoptimizing each schedule on validation would reduce the estimated gross advantage from 31.25 to 12.50 points. This is a hindsight diagnostic and cannot be deployed on those starts. Even that diagnostic gives at least 12.50 points on all nine viable conditions, above the five-point price. Merely retraining the decision rule on this same grid would not establish a need for selective sensing.

### Limitations and decision

- The packet decoder achieves 100% balanced walking accuracy and 99.02% pushing accuracy. Prior-only accuracy is 50% by construction. The paid channel is close to revealing the support and already exceeds the intended 80% ceiling in several conditions. The unrestricted best fixed design sequence achieves 43.75% and 50% on validation. The corresponding support-aware design policies achieve 82.81% and 100%.
- All 4,608 walking branches reduce to 64 independent resets, half for validation. Pushing has two fixed physical modes and 512 validation noise draws. Very narrow or constant resampled contrasts arise from deterministic mechanics and shared draws. They give no uncertainty over new object types, gates or training banks.
- The fitted planner has calibration outcomes for every waypoint and only two command choices in time. Its advantage on pushing is a descriptive result under a uniform grid measure. It is not evidence for zero-shot transfer or for a learned world model.
- Stop before neural training. A next development proposal is to vary the number of corrective actions **after** packet delivery while matching total deadline and first movement, with a predeclared rule for feasibility on both supports. Use fresh starts and test a simple remaining-time rule. Retain the current price, all failed conditions and the unchanged original A1 comparison.

## Reproduction

From the repository root, use the Python stack in [protocol.md](protocol.md). The first two commands use only the development archive. Python 3.12.16 was used. The checker enumerates all packet-dependent pairs of sequences, filtering them for a common first command or a fully shared sequence. It independently verifies all 130 design maxima, reoptimized diagnostics and transferred policy means.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python revision/timing_score.py > /tmp/measurement-timing.json
cmp /tmp/measurement-timing.json revision/timing.json
python revision/timing_check.py
```

With the same pinned external assets as the original MuJoCo benchmark and RL, BAM and WALK set as in protocol.md, regenerate in a fresh directory.

```sh
export PYTHONPATH="$BAM:${PYTHONPATH:-}"
out=$(mktemp -d)
for i in 0 1 2 3 4 5 6 7
do
  python revision/timing_generate.py "$RL" "$WALK" "$i" 8 > "$out/$i.rows" || exit 1
done
cat "$out"/*.rows | gzip -n -9 | cmp - revision/timing.jsonl.gz
```

The score file and all 72 branches of the first new reset reproduced byte for byte. The full bank was generated once. The scripted examples check one early commitment, one late commitment and an uninformative channel.
