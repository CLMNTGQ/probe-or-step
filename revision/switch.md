# What does a sensor packet change after the arc?

26 December 2026 · Development replay on the historical two-tile bank · [Design](switch_design.md) · [Decision](../AIDR/0016-compare-keeping-correcting-and-probing-as-separate-interventions.md) · [Reproduce](../sweep/verify_switch.sh)

**Simulation limitation.** The [motor audit](../sweep/MOTOR-AUDIT.md) found a friction indexing error in the original dynamics. All 16 sampled trajectories changed under the corrected lookup. The scores below describe the historical version only.

## The initial choice depends on the alternatives

The original selector could choose forward motion or an arc. At a five-point charge, using the new ridge rule for corrections beats forward motion by 9.570 points but trails the fitted uninterrupted command by **21.889 points**. Even a perfect final correction cannot close that gap on average in the [two-option calculation](ceiling.md).

The [post hoc extension](menu_design.md) allows the robot to pick that uninterrupted command too. For each public query it estimates the three net scores on fitting families before moving. The free comparator chooses between uninterrupted and forward motion by the same fitting procedure.

| Policy at a five-point charge | Uninterrupted | Forward | Arc | Net points |
| --- | ---: | ---: | ---: | ---: |
| Fitted uninterrupted command only | 720 | 0 | 0 | 57.016 |
| Three choices, arc packet masked and first choice refitted | 594 | 60 | 66 | 60.869 |
| Three choices, goal and radius alone for the first choice | 576 | 72 | 72 | 60.822 |
| Three choices, both packets available after motion | 592 | 60 | 68 | **60.971** |

The three-option rule gains **2.055 points** [1.865, 2.248] against the fitted free alternative. Masked motion contributes +2.460, the arc reading +0.067, the displaced free reading 0.000 and payment −0.472. The fee applies to 68 of 720 queries. The same rule gains 3.955 [3.611, 4.299] against the uninterrupted command alone.

**All 68 paid choices still beat their free alternative with the arc packet masked and the fee charged.** All target (180, −70) mm, split evenly between radii 10 and 25 mm. On the full grid, observing the arc packet adds 0.067 points [0.018, 0.117] with initial choices fixed, 0.102 [0.052, 0.153] when the masked selector chooses again, and 0.126 [0.081, 0.170] relative to shuffled arc decisions at fixed initial choices. The movement itself explains most of the gain. This single-target concentration limits generalization.

[Three-option policies and regret](../sweep/switch/menu.csv) · [All contrasts](../sweep/switch/menu_contrasts.csv) · [Every query](../sweep/switch/menu_queries.csv) · [Original two-option fees](../sweep/switch/fees.csv) · [Calibration](../sweep/switch/calibration.csv)

## Better positions, worse action differences

At fixed motion, the arc rule switched 706 times in 92,160 dependent state–query comparisons. It rescued 136 failures, spoiled 66 successes and left 504 outcomes unchanged. Its gain against the primary command alone is **0.076 percentage points** [0.023, 0.129]. This calculation uses the arc on every query. The 0.067 above uses only selected arcs and retains the full grid as denominator. Forward motion produced two rescues and one loss in 36 switches.

| Arc forecast error per coordinate, mm | Fitting mean | Full ridge |
| --- | ---: | ---: |
| All endpoints | 9.364 | 7.335 |
| Shift shared by eight commands | 9.053 | 6.816 |
| Change from continuing the arc | 3.604 | 4.283 |
| Gap between the two available corrections when distinct | 4.093 | 4.356 |
| All 28 pairwise differences | 3.621 | 4.096 |

**The proposed action-response mechanism fails the physical test.** Predicting the common shift explains the endpoint improvement. Relative to shifting the entire template by the predicted continuation, the full rule gains 0.038 points [−0.013, 0.089]. The [post hoc audit](switch_audit.md) shifts the template by its predicted centroid and finds a similarly unresolved difference of 0.033 [−0.008, 0.073]. Forward endpoint error also worsens, from 10.968 to 12.172 mm.

[Physical errors and privileged controls](../sweep/switch/physical.csv) · [Switch counts](../sweep/switch/outcomes.csv) · [Independent all-pair reconstruction](../sweep/switch/decomposition.csv) · [Failures and rescues by goal](../sweep/switch/goals.csv) · [Cells](../sweep/switch/cells.csv)

## What is specific to the floor?

In an [exploratory attribution](attribution_design.md), the evaluator randomly pairs the decision with either floor at fixed family, launch and query, including the correct assignment. Correct matching adds 0.034 points [0.015, 0.056] after the arc. This contrast exceeds the translation control by 0.022 [0.006, 0.041] and the centroid control by 0.020 [0.008, 0.034]. The launch contrast of 0.029 [−0.004, 0.062] remains uncertain. The two contrasts share an interaction. Their sum would count that term twice.

The [decomposition](../sweep/attribution.csv) reconciles the 70 net rescues in equivalent successes. Independent assignment contributes −52.02, family covariance +72.02, launch +19, floor +23.5 and interaction +7.5. Matching can help a few binary decisions even when the average error on action differences grows. This association does not establish floor identification, physical memory or a need for a world model.

## Reproduction and limits

Run `bash sweep/verify_switch.sh` from the repository root with Python 3.12.16 and NumPy 2.3.5. It checks the archive, refits the fixed ridge and training-only menus and reproduces all tables. A [second implementation](../sweep/test_menu.py) rebuilds the 16 fitting folds and held scores from raw trajectories by augmented least squares. The [SVD audit](../sweep/audit_switch.py) checks arc and forward switch counts independently. The [tests](../sweep/test_switch.py) cover translation, response, nulls, packet length and future-data corruption. Menu query choice codes 0, 1 and 2 mean uninterrupted, forward and arc respectively. The physical and switch tables use prefix command IDs 6 and 2.

All intervals are descriptive pointwise 95% intervals from 5,000 paired family resamples, conditional on fits and, for the decision shuffle, observed rates. Fitting used families 256–271. The 32 exposed evaluation families 320–351 supply two launches and two floor slots each, including identical-floor controls. The 720 queries reuse these states. No independent confirmation, neural training, new simulation, hardware or change to [A1](A1.md).

The archive supplies samples at 800, 1,000 and 1,200 ms for the correction at 1,200 ms. The endpoint is at 1,600 ms. The companion study's 1,400 and 1,600 ms sensor readings are future targets. None may inform this decision. The proposed 1,000 ms fork also excludes the 1,200 ms reading. No companion predictor was used here.
