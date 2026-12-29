# When does the second reading pay?

29 December 2026 · [Protocol fixed before scoring](DESIGN.md) · [Decision code](value.py) · [Checks](results/checks.csv)

**The general two-goal criterion fails.** Under equal prior probabilities and a five-point access fee, the late bit beats the best free launch and the matched conditional exchange in 10 of 24 stiffness cases and 0 of 24 relaxation cases. No contrast at any level passes both goals on all three masses. The decision maker knows the equations, the two candidate worlds and their probabilities. These are exact expected values for the specified binary channels, with numerical integration of the motion. There is no trained policy here.

## Value after the best free choice

The entries below are percentage points of expected success gained by the best two-bit plan over the best free-bit plan after charging five points once, **if access is purchased**. A negative value leads to declining the purchase. Each cell reports the −10 mm goal followed by the +10 mm goal. All launches are available to both plans. Levels add relaxation, a spring engaging above 10 mm and a second moving mass in order.

| Hidden property | Level | 0.55 kg | 1 kg | 1.45 kg |
| --- | ---: | ---: | ---: | ---: |
| Stiffness | 0 | −5 / −5 | +32.22 / +27.07 | −5 / −5 |
| Stiffness | 1 | −5 / −5 | +27.28 / +27.28 | −5 / −5 |
| Stiffness | 2 | +17.99 / −5 | +27.60 / +34.22 | −5 / −5 |
| Stiffness | 3 | −5 / −5 | −5 / +32.95 | +32.54 / +35.13 |
| Relaxation time | 0, 1, 2, 3 individually | −5 / −5 | −5 / −5 | −5 / −5 |

All ten stiffness wins at this prior retain the best free launch. For example, at 1 kg on level 2 with a +10 mm goal, both launch at 0.24 m/s. Gross success increases from 57.30% to 96.52%. With the same movement and decoder, exchanging the second bit among cases sharing the first bit gives 50.99%. The second reading helps select the correction.

**Why relaxation fails here.** In a descriptive breakdown, with the launch held fixed, the second bit increases gross success for 20 of 96 relaxation cases including all four launch options. Allowing a different launch without payment removes this gain. In 23 of the 24 contexts a free plan already succeeds with probability one. In the remaining context, level 3 at 0.55 kg with a +10 mm goal, even perfect identification gives zero success. This ceiling concerns the specified actions and goals. It leaves open whether the observed motion can identify the relaxation time.

## Sensitivity

Each count requires a strict win against both controls after the fee. The denominator is 24 stiffness cases per cell. All corresponding relaxation counts are zero, including six level-0 nulls. Different fees reuse the same underlying trajectories.

| Prior probability of high stiffness | Free access | 1 point | 5 points | 10 points |
| ---: | ---: | ---: | ---: | ---: |
| 0.1 | 10 | 10 | 10 | 0 |
| 0.5 | 10 | 10 | 10 | 10 |
| 0.9 | 10 | 10 | 10 | 0 |

At either uneven prior, the smallest positive five-point margin is only 0.000981 points, on level 3 at 1 kg with the +10 mm goal. It remains positive at 1 ms (0.000985). Small changes in noise or the physical model could reverse this decision. Counts across levels are engineering cases, with no sampling-based confidence claim.

## Information boundary and verification

The free reading is a noisy threshold bit at 40 ms and the purchased bit is available at 100 ms before correction. Launch and purchase are selected from expected utility before seeing either observation. For each packet the evaluator maximizes joint probability of success over 25 corrections. The exchange control applies that same correction rule after substituting the conditional mixture of paid bits given the free bit. As a randomized free-bit rule this control cannot beat the optimal free rule for the same motion. It checks the attribution of gain to the bit's information. All probabilities use the known prior, with no empirical calibration or extrapolation.

At 2 ms and 1 ms the uncorrected 40, 100 and 200 ms displacements agree with the [shared equations](dynamics.py) within 6 × 10⁻¹⁵ mm. Reversing the hidden worlds reproduces every position exactly after reordering. The largest step discrepancies are 0.000338 mm or less at 40 ms, 0.000727 mm or less at 100 ms, and 0.002453 mm or less at 200 ms. Across 4,800 trajectories no binary outcome changes in 9,600 goal comparisons. All 144 five-point decisions agree.

[Study 01](https://github.com/CLMNTGQ/Physical-JEPA/tree/main/fixtures) predicts uninterrupted motion on other body and material combinations. Three initial velocities and the 200 ms endpoint are shared. Its forecasts lack the 100 ms velocity change and its training inputs differ from these bits. Forecast transfer would require predictions of the corrected branches from permitted observations. Keep the [robot protocol](../revision/A1.md) independent. No walking evidence, confirmation family or JEPA comparison enters this calculation. For the 2 January 2027 review, retain the successful stiffness cases as checks under model uncertainty. Require a free-policy ceiling below one and successful corrections in both worlds before interpreting any new relaxation task.

## Replay

From the repository root, run `bash fixtures/verify.sh` with Python 3.12.16 and NumPy 2.3.5. No second checkout is needed. The [checks](test_value.py) compare the linear launches with an analytic solution and independently enumerate all distinct deterministic decoder outcomes for the 576 fixed-launch decisions.

- [Motions](results/motions.csv) stores mm at 40 and 100 ms and endpoints for corrections indexed 0 to 24 in ascending order from −0.60 m/s.
- [Launches](results/launches.csv) records conditional exchange, free, blind, uninterrupted and perfect-information scores for each motion. The rule columns contain correction indices in binary packet order with the earlier bit first.
- [Prices](results/prices.csv) compares the best plans over launches and includes zero-launch controls. Gross scores are probabilities. Fields ending in `_pts` are percentage points.
- [Summary](results/summary.csv) groups six mass and goal cases per contrast, level, prior and fee.
