# Can any suffix selector rescue the original menu?

26 December 2026 · Post hoc upper bound on the exposed 60 + 20 development bank. [Reconstruction](../sweep/ceiling.py) · [Four prices and all goals](../sweep/ceiling.csv) · [Original contexts](../sweep/results/contexts.csv)

An unrestricted choice of the final 400 ms cannot make the two original starts competitive on average. At a five-point price their ceiling is **36.634 net points**. A single uninterrupted command fitted separately for each public query reaches **57.016**. This 20.382-point shortfall applies to this menu and the original equal weighting.

## Where the shortfall comes from

| Goal in mm | Best of two starts with perfect correction | Fitted uninterrupted | Difference in points |
| --- | ---: | ---: | ---: |
| (0, 0) | 0.000 | 100.000 | −100.000 |
| (100, 0) | 48.123 | 38.411 | +9.711 |
| (180, −70) | 83.018 | 68.316 | +14.702 |
| (180, 70) | 27.713 | 54.140 | −26.427 |
| (250, 0) | 24.316 | 24.213 | +0.103 |

Both starts move away from the origin. That goal alone contributes −20 points to the five-goal mean. The opposite lateral goals also show strong asymmetry. Keep every goal. A claim about all individual goals would be false.

## What changes if the uninterrupted command is available at launch?

For each public query, take the best of the fitted uninterrupted command and an oracle-corrected forward motion as the free alternative. After charging five points, an oracle-corrected arc strictly beats this reference in 72 of 720 queries. The same 72 already win with the arc packet masked and the correction fitted on training starts. All involve (180, −70) mm. With this free alternative and the option to abstain, the average positive arc margin rises from 2.010 to 3.173 points with perfect correction. The ideal signal can increase the margin without adding a single winning query at this price. At ten points, four new wins appear.

This is an optimistic opportunity calculation. In particular, the free reference gets perfect correction on the forward arm, and neither oracle is available at deployment. The result does not measure learned packet value. Compare observable policies at identical motion before drawing that conclusion.

## Computation

Rebuild successes from every archived endpoint and alignment, using all eight suffixes. Fit the uninterrupted command and masked arc suffix on the 16 fitting families, breaking ties by lowest index. For each query, average the best attainable suffix success in each of 128 hidden states (32 families, two launches, two equally weighted tile slots) to obtain the forward and arc ceilings D and P in points. Compare max(D, P − fee) to the fitted uninterrupted score F. The initial maximum is taken **after** averaging over hidden states, separately by public query. Charge the arc once, even when masked. Ties are never wins. Report the means of max(0, P − fee − max(D, F)) and its masked analogue over all queries. The repeated states and 720 queries are dependent.

From the repository root, run the following. All 2,880 reconstructed entries must match the historical context table exactly before the summary is written.

```bash
python sweep/ceiling.py /tmp/probe-ceiling.csv
cmp sweep/ceiling.csv /tmp/probe-ceiling.csv
```

The design and conclusions are exploratory. The [A1 draft](A1.md), historical criteria and seed exclusions remain unchanged.
