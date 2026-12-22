# When does the floor identity change the useful correction?

22 December 2026 · Study 02 · Post hoc analysis of the exposed L0 grid and software checks for a future 50 + 70 experiment.

**Decision.** Keep the negative benchmark. With an arc already executed, the largest value of perfect floor identity across the 144 goal-averaged cells is **1.5625 points** at a matched start with both potential outcome tables available. This is well below the five-point reference price in that specific comparison. A different first movement can change the outcome even with no information. A sensor might also reveal something about the initial state. The conditional calculation leaves both possibilities open.

[Identity opportunities](../sweep/boundary/opportunities.csv) · [All prices and goals](../sweep/boundary/contrasts.csv) · [Threshold crossing](../sweep/boundary/crossings.csv) · [Code](../sweep/opportunity.py) · [Prospective interface](../sweep/decision_boundary.py)

## How often does the best correction depend on the floor?

At a fixed start, prefix, goal and radius, let each world have a set of successful commands out of eight. Success requires terminal distance within the radius and minimum trunk alignment at least 0.5. If either set is empty, the best shared choice already succeeds wherever success is possible. If they intersect, a shared choice works in both. Only nonempty disjoint sets give a gain from knowing the world. With a uniform prior the gain is then exactly 0.5, or 50 points. This is equivalent to taking the mean of the two row maxima minus the maximum of the column means.

The evaluator recomputed the sets from the raw fork coordinates and alignment. The result matched the archived difference of the two oracle scores for every family, prefix and context. We also verified the formula across all 65,536 possible pairs of eight binary outcomes.

| First 60 ticks | Disjoint / comparisons | Families affected / 32 | Rows on either reset | Rows on both resets | Mean value, points | Maximum across 144 cells, points |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Forward, command 6 | 1 / 46,080 | 1 | 1 | 0 | 0.0011 | 0.15625 |
| Arc, command 2 | 88 / 46,080 | 21 | 84 | 4 | 0.0955 | 1.5625 |

A row fixes family, load, tile pair, goal and radius. Each row contributes two reset draws. The denominator per prefix is 32 families × 3 loads × 12 tile pairs × 5 goals × 4 radii × 2 resets. These comparisons reuse outcomes. The family remains the independent unit. The number 46,080 here counts comparisons on an old bank. It has no connection to the proposed size of the new simulator run.

Of the 88 arc opportunities, 85 involve goal 2 at (180, −70) mm and 82 use a 10 mm radius. Only 4 of the 84 affected rows show the opportunity under both resets. The maximum within a single goal reaches 7.8125 points. This concentration and the dependence on reset argue against selecting a goal after inspecting the grid. The older 0.469-point maximum concerns the menu of uninterrupted commands, which is a different intervention.

## Did packet access reverse the observed advantage?

We reconstructed the historical nearest-centroid bit from the fitting families, scored the saved suffix choices directly against the held-out fork outcomes and independently selected the best uninterrupted command on the fitting starts. Live, masked and fixed successes matched the archive for each evaluation family. We compared integer counts against the fee before rounding. Ties count as no purchase.

| Fee, points | Probe beats forward with / without readings, 720 goal-specific contexts | Same comparison after averaging five goals, 144 cells | Probe with readings beats fitted uninterrupted command, 144 cells |
| ---: | ---: | ---: | ---: |
| 0 | 132 / 132 | 72 / 72 | 0 |
| 1 | 132 / 132 | 72 / 72 | 0 |
| 5 | 108 / 108 | 62 / 61 | 0 |
| 10 | 108 / 108 | 36 / 36 | 0 |

In all four goal-specific comparisons the positive sets coincide exactly. These are signs of observed mean contrasts. A first choice based on a prediction is a different quantity. For example, at zero price the historical estimator selects 109 contexts while 132 observed means are positive. See the [pre-action coarsening check](../sweep/results/coarsening.csv).

The only averaged reversal occurs at 120 g, tile 2 and a 10 mm radius. At five points, arc minus forward moves from −0.15625 to +0.46875 points. The change comes from the arc packet on goal 2 and involves five families. Leaving out each evaluation family in turn with the fit held fixed keeps all 32 live margins positive and all 32 masked margins nonpositive. This is a sensitivity check on an already observed crossing. The arc still trails the fitted uninterrupted command by **21.875 points** in that cell.

Across the grid, five-point net gain is −7.60959 points. The masked motion term is −2.64865 points. The probe packet adds −0.01845 and the direct packet adds −0.05751 points. Subtracting these yields +0.03906 points of excess packet gain before deducting the five-point fee. A positive excess can therefore coexist with losses from both decoders.

## What is ready for the next simulator?

The [public interface](../sweep/decision_boundary.py) takes two canonically ordered source libraries, a uniform prior, goal, radius and fee. A fixed predictor returns ten gross success estimates. Prefixes 0–7 are constant commands, including direct 6. Prefix 8 uses command 6 for 30 ticks and holds for 20. Prefix 9 uses 6 for 30 and 5 for 20. The best free choice B comes from the first nine estimates. Ties favor free motion, then the lowest index. The evaluator preserves B in both packet conditions and charges the probe once in each.

The suffix policy sees the public context, commanded prefix and either a detached copy of sensor ticks 1–50 or no packet. Each tick contains 20 channels. The same gait feedback runs in both conditions. A test changes all later readings, including tick 60, and keeps both decisions fixed. A deliberately reused 40/50/60 reader fails that test, as expected. Tick 60 was valid in the 60 + 20 sweep. It arrives 200 ms too late for 50 + 70. Changing tick 50 itself changes the test correction.

These are software checks on constructed inputs. The caller must enforce source provenance, train-only fitting, a disjoint calibration set, a separate evaluation split and the 70-tick continuation in the simulator. The interface cannot detect a predictor that captures privileged data outside its arguments. The old three-sample files cannot be retimed as 50-sample histories.

For the next paired replay, check physical contact by tick 50, correction feasibility, synchronized sensor timestamps, packet masking and within-context shuffling. Retain all failed attempts in the denominator. Require a fitted free reference and comparison with the uninterrupted command before interpreting any gain. If no pair has disjoint successful suffixes, suspend the identity-only claim on that menu. Keep the two studies independent until a predictor covers timed observations and the same command sequences. No change to [A1](A1.md), confirmation allocation, neural fitting or hardware trial.

## Reproduce

Run from the repository root with Python 3.12.16 and NumPy 2.3.5.

```bash
bash sweep/verify_boundary.sh
```

This checks the [original manifest](../sweep/SHA256SUMS), replays the historical scores and 180 exact cases, runs the [tests](../sweep/test_boundary.py) and compares the three new tables byte for byte. Historical input revision [b2105ef](https://github.com/CLMNTGQ/probe-or-step/tree/b2105ef20ffada2c411e0c10585943f53d24003c/sweep) uses fitting families 256–271 and evaluation families 320–351. All were already exposed. The prospective interface follows the [Démiurge 0.1 settings](https://github.com/CLMNTGQ/Demiurge/blob/4fd3f84c975193ab8f8fc8df15998ec811b14ffa/environment.yaml).
