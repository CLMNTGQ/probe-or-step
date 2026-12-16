# Calibration pilot in simulation

[Interpretation](CALIBRATION.md) · [Plan](WINDOW_NEXT.md) · [Start-level records](calibration_rows.csv)

All estimates use the same validation starts across grids. Each cell gives a percentage or points of success or net utility, with one descriptive standard error across independent starts. These uncertainties condition on the fitting bank. Every comparison uses the full denominator.

![Decision and access effects](calibration.png)

| Measure | Walk | Walk fine | Push | Push fine |
|---|---:|---:|---:|---:|
| Starts | 32 | 32 | 256 | 256 |
| Switch count | 0 | 0 | 88 | 91 |
| State gain reoptimized on evaluation bank | 7.81 | 10.94 | 0.00 | 0.20 |
| Failed checks | switch, transfer, same, access | switch, transfer, access | transfer, same | transfer, same |

Transfer and same compare a single direct continuation with a separate one for each gain, using fitting and evaluation optima respectively. Different requires disjoint sets of training-optimal direct plans. Access and sensor refer to the public four-neighbor rule. Pre-probe state decoding is 50% by construction.

## Paired planner and direct checks

| Measure | Walk | Walk fine | Push | Push fine |
|---|---:|---:|---:|---:|
| Paid only with a reading | 0.00 ± 0.00 | 0.00 ± 0.00 | 34.38 ± 2.97 | 35.55 ± 3.00 |
| Same with perfect reading | 0.00 ± 0.00 | 0.00 ± 0.00 | 34.38 ± 2.97 | 35.55 ± 3.00 |
| Refuse with access | 81.25 ± 7.01 | 78.12 ± 7.42 | 49.61 ± 3.13 | 58.98 ± 3.08 |
| Already paid blind | 18.75 ± 7.01 | 21.88 ± 7.42 | 16.02 ± 2.30 | 5.47 ± 1.42 |
| Gain from access | 0.00 ± 0.00 | 0.00 ± 0.00 | 13.51 ± 1.22 | 14.12 ± 1.23 |
| No successful branch | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| Fixed direct success | 43.75 ± 4.35 | 43.75 ± 4.35 | 29.69 ± 1.87 | 29.69 ± 1.87 |
| State-aware direct success | 46.88 ± 3.12 | 51.56 ± 4.75 | 28.71 ± 2.15 | 29.69 ± 2.09 |
| Transferred gain | 3.12 ± 4.99 | 7.81 ± 5.99 | -0.98 ± 1.16 | 0.00 ± 0.96 |
| State gain when start is known | 10.94 ± 3.71 | 10.94 ± 3.71 | 15.43 ± 1.45 | 17.19 ± 1.49 |

## Public history

| Measure | Walk | Walk fine | Push | Push fine |
|---|---:|---:|---:|---:|
| Four-neighbor switch | 18.75 ± 7.01 | 12.50 ± 5.94 | 31.25 ± 2.90 | 43.75 ± 3.11 |
| Four-neighbor purchase | 46.88 ± 8.96 | 46.88 ± 8.96 | 66.02 ± 2.97 | 64.06 ± 3.00 |
| Denied utility | 45.47 ± 3.83 | 48.28 ± 4.45 | 58.81 ± 2.00 | 59.34 ± 2.00 |
| Allowed utility | 46.09 ± 3.46 | 49.22 ± 4.12 | 66.85 ± 2.08 | 69.59 ± 2.08 |
| Access gain | 0.63 ± 1.63 | 0.94 ± 1.61 | 8.05 ± 1.73 | 10.25 ± 1.74 |
| Reading at chosen movement | 1.56 ± 1.56 | 1.56 ± 1.56 | 9.22 ± 1.53 | 12.05 ± 1.51 |
| Change of motion with reading masked | -0.94 ± 0.35 | -0.62 ± 0.30 | -1.17 ± 1.03 | -1.80 ± 1.10 |
| Frequency rule utility | 45.94 ± 3.46 | 45.94 ± 3.46 | 35.06 ± 2.76 | 35.90 ± 2.65 |
| Frequency rule access gain | 1.56 ± 1.56 | 1.56 ± 1.56 | 5.53 ± 2.11 | 3.13 ± 2.28 |

## Post hoc controls with the same four-neighbor reader

| Measure | Walk | Walk fine | Push | Push fine |
|---|---:|---:|---:|---:|
| Forced direct | 45.31 ± 3.45 | 46.88 ± 3.85 | 51.95 ± 1.95 | 56.84 ± 1.96 |
| Direct with true gain | 51.56 ± 4.19 | 51.56 ± 4.19 | 65.23 ± 2.15 | 70.70 ± 2.25 |
| Direct state gain | 6.25 ± 3.72 | 4.69 ± 3.45 | 13.28 ± 1.71 | 13.87 ± 1.79 |
| Forced positive | 12.19 ± 4.27 | 12.19 ± 4.27 | 62.52 ± 2.10 | 67.27 ± 2.10 |
| Forced negative | 35.62 ± 4.16 | 40.31 ± 4.11 | 56.03 ± 2.18 | 60.36 ± 2.30 |
| Adaptive minus direct | 0.78 ± 2.10 | 2.34 ± 2.50 | 14.90 ± 2.07 | 12.75 ± 1.84 |
| Adaptive minus positive | 33.91 ± 5.13 | 37.03 ± 5.90 | 4.34 ± 1.49 | 2.32 ± 1.23 |
| Adaptive minus negative | 10.47 ± 4.13 | 8.91 ± 4.48 | 10.83 ± 1.96 | 9.23 ± 1.77 |

Forced probes use their readings and pay the same fee. Direct state information is hypothetical and free. The post hoc comparisons cannot change the gate decision.
