# Does a remaining correction make it safe to wait?

**Phase 3 exploratory amendment 7 · 12 December 2026.** Development only, before new trajectories. Keep the approved measurement timing direction, the previous [negative walking screen](TIMING.md), original goal and price. No test, neural training or protocol freeze. The following finite policy benchmark is a precondition for a later transfer study.

## Controlled factors

Reuse one recorded packet per initial state and physics condition. It costs 0.05 success units at the first decision or arrives free after one or two commands. The controller schedules three commands against a fixed deadline. At the outset it knows which future slots the actuator interface permits it to revise. For each of four masks (neither, second only, third only, both), an unpaid plan must use the same commands across packet outcomes except at slots that are both revisable and still in the future at delivery. An early buyer may use the packet to set the whole plan before any command. There are no later supervisory observations. Thus all masks allow the same physical sequences. The intervention changes feedback rights only. Zero remaining slots is a control for completely precommitted plans. Do not equate time remaining with the ability to respond.

- Walk. After the original 25-tick 0.20 m/s approach, branch over dense indices 1,4,6,9 at each of three stages lasting 20,30,30 ticks, followed by 25 hold ticks. Keep turn25 within 1 cm and 10 degrees over the final ten samples and check falls. Evaluate a balanced pair of floor solver constants 0.020 and 0.065 s and a second pair 0.020 and 0.050 s. The second pair varies simulated contact response. It does not change rigid-body inertia. Both use the same 0.020 branch. New development resets 2026121900–2026121995 in ascending order, first 48 design, last 48 validation.
- Push. Keep the original command 1, then three two-second slots allowing all seven ordinary commands. Preserve the 13 cm goal, 4.5 cm tolerance and balanced friction 0.14 or 0.23. Cross masses 0.80 and 1.12 kg with common standardized sensor noise. Use 512 design and 512 validation noise draws. Mass condition is known, friction hidden. No new objects are inferred from noise replicates.
- Both. Reuse the complete waypoint grids from TIMING.md, including unrestricted, at the end of the first command. Independent of schedule and price, a scenario qualifies on design if each support has some sequence with at least 20% success. Include all design-qualified scenarios in validation even if they fail there. Report counts and results by physics condition, averaging scenarios within physics, then physics equally. If a physics condition has no qualified scenario, leave the aggregate unresolved. Reuse the existing development stream namespace, reserve 110–119, no test seed.

## Comparisons

Fit each physics condition's binary packet decoder on design only. Use empirical joint frequencies of packet and sequence success. Maximize expected success exactly by grouping sequences on the commands that must agree before the packet can be used. Break ties in lexicographic order. Freeze those policies on validation. Use the same policies in every purchasing comparator. A design planner buys when the fitted immediate advantage exceeds 0.05. Compare against always buying, always waiting, one decision per delay, one per delay and revision mask, and a stronger rule with a separate threshold on absolute waypoint-to-goal distance for each physics, delay and mask. Fit both threshold directions on design, handle the unrestricted case separately. Fit all rules before validation scoring. Equal weight across the eight scheduling combinations, with a separate check excluding zero available slots. Scores condition on the design bank. Resample validation reset IDs 5,000 times keeping all measurements, physical variants, gates and schedules paired. Controls require monotone empirical optimum as revision rights expand, equality of a fully committed late plan and no packet, and agreement with brute force on small and sampled real cases.

Report the change from zero to one and two editable slots at fixed delay and the two choices of a single slot. Count cases where revisability alone switches the design decision from pay to wait and check the same signs on validation. An effective schedule-dependent rule must improve over simple policies in both tasks. Use a one-point net gain over the distance rule with a positive descriptive lower bound on both tasks as a proposed development screen before any neural work. Include uncertainty and the A1 decoding, ceiling and oracle limitations. Do not change the price or select a favorable subset after scoring.

## Development decision · Stop before neural training

**Correction rights change whether early access pays. The empirical planner did not clear the one-point screen against the fitted distance rule in either task.** This is evidence from simulation on the same waypoint grid used for fitting, without a test of transfer to unseen environments.

[Full scores and decisions](recovery.json) · [Compressed development data](recovery.npz) · [Reference](recovery_score.py) · [Independent enumeration](recovery_check.py)

### Same delivery time, different correction rights

Success in percent before price on validation, averaged over design-viable conditions. The free packet arrives after one command. Locked requires all three commands to be precommitted. The two middle columns with a single editable command hold delay and correction count fixed.

| Condition | Viable / total | Locked | Second only | Third only | Both | Early | Buy → wait, locked to both |
|---|---:|---:|---:|---:|---:|---:|---:|
| Walk, 0.020 / 0.065 s | 9/27 | 54.51 | 76.50 | 75.35 | 74.88 | 80.90 | 4/9 |
| Walk, 0.020 / 0.050 s | 9/27 | 76.04 | 93.63 | 92.48 | 93.63 | 91.90 | 9/9 |
| Push, 0.80 kg | 45/103 | 71.11 | 73.29 | 73.29 | 73.29 | 99.38 | 2/45 |
| Push, 1.12 kg | 35/103 | 50.00 | 79.06 | 79.06 | 79.06 | 98.44 | 21/35 |

All qualified rows remained viable on validation. The last column counts design reversals reproduced on validation, keeping the five-point cost fixed. All 13 walking and 23 pushing reversals of this specific type repeated. This does not hold for every intervention. For example, when only the third command was editable on the 0.050 s walking condition, two of four predicted reversals repeated. Conditions share trajectories and can encode equivalent constraints. Counts are not independent replicates.

On the unrestricted 1.12 kg push, immediate delivery succeeds 98.44% of the time. A locked plan succeeds 50%. Permitting revisions to both remaining commands raises the free delayed plan to 98.44%. The same initial packet and price therefore yield an early net benefit of +43.44 points under commitment and −5.00 points with recourse. On pushing, the second and third slots were equally useful on average. Order has limited importance here because the object comes to rest between additive pulses and only the first waypoint is constrained.

The design optimum cannot deteriorate when adding options. Validation success can deteriorate when the expanded policy class changes which sequences the small design bank selects. This explains why the empirical ordering cannot be assumed on new starts. For example, on 0.065 s walking, allowing both corrections yielded less validation success than allowing the second alone.

### Does planning outperform a simpler rule?

Net utility × 100 across all eight schedules, equal weight per physical condition. Delay-only and mask rules pool physical variants with those same weights. The distance rule has separate parameters for each known physical condition and schedule. It can exploit local calibration, as can the planner.

| Purchase rule | Walk | Push |
|---|---:|---:|
| Always wait | 77.11 | 70.32 |
| Always buy | 81.40 | 93.91 |
| Delay only | 81.40 | 93.91 |
| Delay and revision mask | 81.76 | 93.91 |
| Distance threshold | 83.33 | 95.49 |
| Empirical planner | 82.87 | 95.97 |

Planner minus distance is −0.46 points [−1.20, +0.27] in walking and +0.48 [+0.48, +0.48] in pushing. Excluding fully committed schedules gives −0.74 and +0.60 points. The very narrow pushing interval arises because the rules disagree on cases where the difference is a fixed price. It covers observation noise alone. The gates, masses, training banks and objective are fixed.

**Post hoc diagnostic.** For each condition, waypoint and schedule, let x be the validation mean advantage of early delivery after price and b the distance rule's binary decision. The best lookup table fitted with hindsight could add at most max(x,0) − bx over that rule. The weighted average is 0.773 points for walking and 0.481 for pushing. This is a finite-bank ceiling for a buyer limited to these same public inputs and the same two downstream policies. It is not a population bound, a claim about a new task, or a bound on changing the controller itself. The check is reproduced by recovery_check.py.

### Why the screen failed

The decoded packet identifies the hidden support on 100% of walking examples and 98.93% and 98.44% of pushing examples. Before access the prior alone gives 50% by construction. The support-aware design policies achieved 80.90%, 91.90%, 100% and 100% respectively. The corresponding best design-fixed sequences scored 54.51%, 76.04%, 71.11% and 50% on validation. The measured oracle gaps exceed ten points on average, but the high-success regimes and lack of variation in individual pre-purchase evidence limit the study. A small calibration table can absorb most variation across familiar scenarios.

Next design question for review: does an inexpensive, noisy signal from each individual contact help a controller anticipate whether later correction will work on an unseen trajectory? Keep the expensive packet hidden until purchased or delivered. Compare an equally informed direct predictor and a physical filter, first checking for room over both using independent development scenarios. Do not select new scenarios by performance of a learned predictor. No such trajectories have been collected in this amendment.

## Reproduction and data layout

Use the Python 3.12 environment from [protocol.md](protocol.md). From the repository root:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python revision/recovery_score.py > /tmp/recovery-check.json
cmp /tmp/recovery-check.json revision/recovery.json
python revision/recovery_check.py
# Optional regeneration with the same RL, BAM and WALK paths as previous forks
out=$(mktemp -d)
bash revision/recovery_run.sh "$out/recovery.npz"
python - "$out/recovery.npz" <<'PY'
import sys
import numpy as np
a,b = np.load(sys.argv[1]),np.load('revision/recovery.npz')
assert set(a.files)==set(b.files) and all(np.array_equal(a[k],b[k]) for k in a.files)
PY
```

The archive holds 96 resets × 3 contact settings × 64 sequences = 18,432 walking trajectories represented by sufficient statistics. Axes follow seed order, solver constants 0.020, 0.065 and 0.050 s, and lexicographic local command order. The shared first packet is in x, longitudinal waypoint in mid, and errors stores maximum position and angular errors over the final ten samples and minimum up projection. No full simulator traces are implied. Pushing is computed analytically. The JSON uses zero-based flattened sequence IDs and the order locked, second, third, both, early, support. The eight purchase entries use the four masks in that order at delay one, then delay two. Interval arrays contain mean, lower and upper percentile.

The first design and validation resets were each regenerated exactly, including all 384 branch summaries. A second scoring run matched byte for byte. An independent exhaustive policy enumeration checked every design optimum and every transferred success rate across all 260 conditions. These are internal checks, not independent replication.
