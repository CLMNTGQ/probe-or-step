# Online adaptation in simulated pushing

[Plan and interpretation](ADAPT.md) · [Estimates](adapt.json) · [Archived branches](adapt.npz)

Exploratory development. Utilities per 100 starts charge five points per optional pulse. Paired differences in points include descriptive 95% intervals. Each comparison uses 48 physical pairs, eight noise sequences per pair and five fits. The two unfamiliar laws share all these draws.

![Paired contrasts for adaptive JEPA](adapt.png)

## Which gains survive the controls?

| Condition | Versus adaptive Bayes | Versus no embedding loss | Versus fixed drag | Purchase only, Bayesian continuations |
|---|---:|---:|---:|---:|
| Two unfamiliar laws, equally weighted | +1.45 [+0.25, +3.19] | +0.23 [-0.05, +0.60] | +4.16 [+1.21, +8.22] | +0.78 [+0.17, +1.59] |
| Calibration law | +0.47 [-0.19, +1.24] | -0.01 [-0.48, +0.47] | -0.57 [-1.54, +0.34] | +0.01 [-0.33, +0.35] |
| Stronger linear drag | +1.41 [-0.59, +4.99] | -0.12 [-0.74, +0.25] | +4.20 [+1.11, +9.00] | +0.27 [-0.62, +1.24] |
| Quadratic drag | +1.49 [-0.40, +4.64] | +0.01 [-0.03, +0.05] | +7.52 [+1.84, +15.30] | +0.92 [+0.11, +2.28] |
| Weaker reverse actuation | +1.41 [+0.32, +2.88] | +0.45 [-0.12, +1.18] | +0.81 [-1.61, +2.70] | +0.63 [-0.02, +1.48] |

## Directional observability control

Of 1920 paired fit–object–noise histories, 1378 (71.77%) contained no reverse command before the purchase. The positive probe also produces identical packets in both worlds. The following results condition on this subset and grant the oracle the mass and friction.

| Quantity | Value |
|---|---:|
| Common successful plan without probing (%) | 99.637 |
| Common successful plan with probing (%) | 89.478 |
| Oracle given the law | 100.000 |
| Oracle given only equal prior odds | 99.819 |
| Value of revealing the law (points) | 0.181 |
| Histories with strict loss (%) | 0.363 |

## Two unfamiliar laws, equally weighted

| Response model | Success (%) | Probe (%) | Never | Always | Selective | Larger budget subset |
|---|---:|---:|---:|---:|---:|---:|
| Physics, narrow range | 68.72 | 28.31 | 65.83 | 71.98 | 67.31 | 70.60 |
| Physics, fixed drag | 73.07 | 48.41 | 69.95 | 70.57 | 70.65 | 67.27 |
| Physics, adaptive | 76.61 | 53.57 | 72.97 | 71.30 | 73.94 | 71.60 |
| Learned, fixed drag | 73.59 | 46.07 | 69.66 | 70.83 | 71.29 | 68.90 |
| Learned, adaptive | 77.79 | 52.47 | 73.44 | 71.82 | 75.16 | 72.06 |
| JEPA loss, fixed drag | 73.54 | 46.30 | 69.74 | 70.86 | 71.23 | 69.27 |
| JEPA loss, adaptive | 78.02 | 52.60 | 73.33 | 71.85 | 75.39 | 72.28 |

The larger budget uses only the first 12 pairs and four draws per fit. Within that subset the adaptive JEPA minus adaptive Bayes gap is +0.68 points.

| Adaptive response | Shift AUROC | RMSE before (mm) | RMSE after (mm) | Selected sensor contribution |
|---|---:|---:|---:|---:|
| Physics, adaptive | 0.527 | 39.41 | 37.51 | +4.53 [+2.03, +7.40] |
| Learned, adaptive | 0.523 | 39.30 | 37.90 | +4.69 [+2.24, +7.45] |
| JEPA loss, adaptive | 0.523 | 39.31 | 37.82 | +4.77 [+2.27, +7.55] |

Displacement errors cover every ordinary action, with optional feedback simulated for all starts. The sensor contribution compares observed and masked pulses at matched motion on selected actions, averaged across all starts. The stable AUROC is a self-comparison.

Adaptive JEPA minus never +2.06 [-1.47, +6.34]. Adaptive JEPA minus always +3.54 [+0.21, +7.77].

| Change | Total | Decision share | Continuation share |
|---|---:|---:|---:|
| Expand physics range | +3.34 [-1.60, +9.59] | -0.38 [-1.98, +1.22] | +3.72 [-0.78, +10.01] |
| Adapt physics | +3.28 [+0.89, +6.74] | +0.25 [-0.37, +0.95] | +3.03 [+0.78, +6.45] |
| Adapt learned model | +3.87 [+1.00, +7.78] | +0.68 [-0.70, +2.15] | +3.19 [+0.95, +6.52] |
| Adapt JEPA model | +4.16 [+1.21, +8.22] | +0.88 [-0.53, +2.41] | +3.28 [+1.00, +6.65] |
| Adaptive Bayes to adaptive JEPA | +1.45 [+0.25, +3.19] | +0.83 [+0.21, +1.65] | +0.62 [-0.26, +1.76] |

Missed criteria (diagnostic only) — plain, never.

## Calibration law

| Response model | Success (%) | Probe (%) | Never | Always | Selective | Larger budget subset |
|---|---:|---:|---:|---:|---:|---:|
| Physics, narrow range | 82.60 | 27.81 | 78.28 | 91.41 | 81.21 | 90.40 |
| Physics, fixed drag | 97.92 | 48.44 | 92.55 | 91.30 | 95.49 | 97.23 |
| Physics, adaptive | 97.45 | 54.43 | 92.08 | 90.83 | 94.73 | 96.52 |
| Learned, fixed drag | 98.12 | 45.94 | 92.50 | 91.35 | 95.83 | 97.33 |
| Learned, adaptive | 97.86 | 53.02 | 92.14 | 91.35 | 95.21 | 95.73 |
| JEPA loss, fixed drag | 98.07 | 46.09 | 92.55 | 91.30 | 95.77 | 97.27 |
| JEPA loss, adaptive | 97.86 | 53.28 | 92.14 | 91.30 | 95.20 | 95.31 |

The larger budget uses only the first 12 pairs and four draws per fit. Within that subset the adaptive JEPA minus adaptive Bayes gap is -1.21 points.

| Adaptive response | Shift AUROC | RMSE before (mm) | RMSE after (mm) | Selected sensor contribution |
|---|---:|---:|---:|---:|
| Physics, adaptive | 0.500 | 16.07 | 10.22 | +3.23 [+1.09, +5.78] |
| Learned, adaptive | 0.500 | 16.02 | 10.31 | +3.49 [+1.46, +5.83] |
| JEPA loss, adaptive | 0.500 | 16.02 | 10.30 | +3.59 [+1.56, +5.99] |

Displacement errors cover every ordinary action, with optional feedback simulated for all starts. The sensor contribution compares observed and masked pulses at matched motion on selected actions, averaged across all starts. The stable AUROC is a self-comparison.

Adaptive JEPA minus never +3.07 [+0.45, +5.97]. Adaptive JEPA minus always +3.90 [+0.91, +8.85].

| Change | Total | Decision share | Continuation share |
|---|---:|---:|---:|
| Expand physics range | +14.28 [+5.10, +24.34] | +1.86 [-0.26, +4.36] | +12.42 [+4.24, +21.43] |
| Adapt physics | -0.77 [-1.73, +0.12] | -0.14 [-0.63, +0.41] | -0.62 [-1.51, +0.00] |
| Adapt learned model | -0.61 [-1.60, +0.27] | -0.30 [-0.96, +0.42] | -0.31 [-0.96, +0.21] |
| Adapt JEPA model | -0.57 [-1.54, +0.34] | -0.31 [-0.84, +0.37] | -0.26 [-0.94, +0.34] |
| Adaptive Bayes to adaptive JEPA | +0.47 [-0.19, +1.24] | +0.01 [-0.33, +0.35] | +0.47 [-0.10, +1.25] |

Missed criteria (diagnostic only) — bayes, plain, jepa_fixed, timing, numerical.

## Stronger linear drag

| Response model | Success (%) | Probe (%) | Never | Always | Selective | Larger budget subset |
|---|---:|---:|---:|---:|---:|---:|
| Physics, narrow range | 81.30 | 25.31 | 75.10 | 86.41 | 80.04 | 86.37 |
| Physics, fixed drag | 90.52 | 52.71 | 77.19 | 90.10 | 87.89 | 90.79 |
| Physics, adaptive | 93.02 | 59.79 | 77.86 | 91.04 | 90.03 | 91.52 |
| Learned, fixed drag | 89.79 | 50.52 | 77.76 | 90.16 | 87.27 | 90.96 |
| Learned, adaptive | 94.53 | 59.32 | 80.47 | 90.83 | 91.57 | 93.15 |
| JEPA loss, fixed drag | 89.79 | 50.94 | 77.55 | 90.05 | 87.24 | 91.31 |
| JEPA loss, adaptive | 94.38 | 58.65 | 80.52 | 90.83 | 91.44 | 92.71 |

The larger budget uses only the first 12 pairs and four draws per fit. Within that subset the adaptive JEPA minus adaptive Bayes gap is +1.19 points.

| Adaptive response | Shift AUROC | RMSE before (mm) | RMSE after (mm) | Selected sensor contribution |
|---|---:|---:|---:|---:|
| Physics, adaptive | 0.478 | 23.91 | 15.58 | +12.71 [+6.35, +19.64] |
| Learned, adaptive | 0.482 | 23.71 | 15.98 | +10.36 [+5.21, +16.04] |
| JEPA loss, adaptive | 0.480 | 23.77 | 16.00 | +10.68 [+5.36, +16.51] |

Displacement errors cover every ordinary action, with optional feedback simulated for all starts. The sensor contribution compares observed and masked pulses at matched motion on selected actions, averaged across all starts. The stable AUROC is a self-comparison.

Adaptive JEPA minus never +10.92 [+4.62, +18.76]. Adaptive JEPA minus always +0.61 [-1.25, +2.34].

| Change | Total | Decision share | Continuation share |
|---|---:|---:|---:|
| Expand physics range | +7.85 [+0.74, +15.37] | +4.49 [+2.04, +7.63] | +3.36 [-3.39, +10.73] |
| Adapt physics | +2.15 [+0.43, +4.68] | +1.31 [-0.12, +3.62] | +0.83 [+0.21, +1.80] |
| Adapt learned model | +4.30 [+1.09, +9.15] | +2.29 [+0.41, +5.07] | +2.01 [+0.21, +5.70] |
| Adapt JEPA model | +4.20 [+1.11, +9.00] | +2.04 [+0.32, +4.70] | +2.16 [+0.34, +5.83] |
| Adaptive Bayes to adaptive JEPA | +1.41 [-0.59, +4.99] | +0.27 [-0.62, +1.24] | +1.15 [-0.47, +4.58] |

Missed criteria (diagnostic only) — bayes, plain, always, timing.

## Quadratic drag

| Response model | Success (%) | Probe (%) | Never | Always | Selective | Larger budget subset |
|---|---:|---:|---:|---:|---:|---:|
| Physics, narrow range | 84.27 | 27.92 | 80.10 | 90.99 | 82.88 | 87.96 |
| Physics, fixed drag | 89.90 | 47.08 | 82.19 | 91.09 | 87.54 | 91.38 |
| Physics, adaptive | 96.04 | 52.81 | 88.12 | 91.35 | 93.40 | 96.44 |
| Learned, fixed drag | 89.74 | 45.00 | 81.82 | 90.99 | 87.49 | 91.62 |
| Learned, adaptive | 97.50 | 52.29 | 88.96 | 91.72 | 94.89 | 96.52 |
| JEPA loss, fixed drag | 89.64 | 45.10 | 81.88 | 90.94 | 87.38 | 91.58 |
| JEPA loss, adaptive | 97.50 | 52.08 | 88.65 | 91.72 | 94.90 | 96.52 |

The larger budget uses only the first 12 pairs and four draws per fit. Within that subset the adaptive JEPA minus adaptive Bayes gap is +0.08 points.

| Adaptive response | Shift AUROC | RMSE before (mm) | RMSE after (mm) | Selected sensor contribution |
|---|---:|---:|---:|---:|
| Physics, adaptive | 0.513 | 22.80 | 16.10 | +4.11 [+1.72, +7.29] |
| Learned, adaptive | 0.512 | 22.60 | 16.25 | +4.01 [+1.82, +6.82] |
| JEPA loss, adaptive | 0.513 | 22.59 | 16.18 | +4.01 [+1.77, +6.93] |

Displacement errors cover every ordinary action, with optional feedback simulated for all starts. The sensor contribution compares observed and masked pulses at matched motion on selected actions, averaged across all starts. The stable AUROC is a self-comparison.

Adaptive JEPA minus never +6.25 [+1.99, +11.52]. Adaptive JEPA minus always +3.18 [+0.30, +7.37].

| Change | Total | Decision share | Continuation share |
|---|---:|---:|---:|
| Expand physics range | +4.67 [-0.97, +11.70] | +1.28 [-0.27, +3.03] | +3.39 [-2.21, +10.26] |
| Adapt physics | +5.86 [+1.22, +12.89] | +0.42 [-0.25, +1.57] | +5.44 [+1.12, +12.14] |
| Adapt learned model | +7.40 [+1.82, +15.16] | +1.59 [+0.05, +4.03] | +5.81 [+1.33, +12.42] |
| Adapt JEPA model | +7.52 [+1.84, +15.30] | +1.68 [+0.03, +4.40] | +5.83 [+1.38, +12.47] |
| Adaptive Bayes to adaptive JEPA | +1.49 [-0.40, +4.64] | +1.05 [+0.20, +2.44] | +0.44 [-1.25, +2.58] |

Missed criteria (evaluated) — bayes, plain.

## Weaker reverse actuation

| Response model | Success (%) | Probe (%) | Never | Always | Selective | Larger budget subset |
|---|---:|---:|---:|---:|---:|---:|
| Physics, narrow range | 53.18 | 28.70 | 51.56 | 52.97 | 51.74 | 53.25 |
| Physics, fixed drag | 56.25 | 49.74 | 57.71 | 50.05 | 53.76 | 43.17 |
| Physics, adaptive | 57.19 | 54.32 | 57.81 | 51.25 | 54.47 | 46.77 |
| Learned, fixed drag | 57.45 | 47.14 | 57.50 | 50.68 | 55.09 | 46.17 |
| Learned, adaptive | 58.07 | 52.66 | 57.92 | 51.93 | 55.44 | 47.60 |
| JEPA loss, fixed drag | 57.45 | 47.50 | 57.60 | 50.78 | 55.07 | 46.96 |
| JEPA loss, adaptive | 58.54 | 53.12 | 58.02 | 51.98 | 55.89 | 48.04 |

The larger budget uses only the first 12 pairs and four draws per fit. Within that subset the adaptive JEPA minus adaptive Bayes gap is +1.27 points.

| Adaptive response | Shift AUROC | RMSE before (mm) | RMSE after (mm) | Selected sensor contribution |
|---|---:|---:|---:|---:|
| Physics, adaptive | 0.541 | 50.86 | 50.55 | +4.95 [+1.72, +8.85] |
| Learned, adaptive | 0.534 | 50.77 | 51.07 | +5.36 [+2.19, +9.17] |
| JEPA loss, adaptive | 0.534 | 50.79 | 50.99 | +5.52 [+2.29, +9.32] |

Displacement errors cover every ordinary action, with optional feedback simulated for all starts. The sensor contribution compares observed and masked pulses at matched motion on selected actions, averaged across all starts. The stable AUROC is a self-comparison.

Adaptive JEPA minus never -2.14 [-7.97, +4.10]. Adaptive JEPA minus always +3.91 [-1.52, +10.63].

| Change | Total | Decision share | Continuation share |
|---|---:|---:|---:|
| Expand physics range | +2.02 [-3.54, +8.20] | -2.04 [-4.97, +0.81] | +4.06 [-0.37, +10.50] |
| Adapt physics | +0.71 [-0.76, +2.09] | +0.08 [-0.91, +1.09] | +0.62 [-0.36, +1.82] |
| Adapt learned model | +0.35 [-1.88, +2.19] | -0.22 [-2.42, +1.49] | +0.57 [+0.00, +1.25] |
| Adapt JEPA model | +0.81 [-1.61, +2.70] | +0.08 [-2.15, +1.74] | +0.73 [+0.05, +1.67] |
| Adaptive Bayes to adaptive JEPA | +1.41 [+0.32, +2.88] | +0.61 [-0.02, +1.40] | +0.81 [+0.10, +1.72] |

Missed criteria (evaluated) — plain, jepa_fixed, always, never, timing.

Each share averages the two orders of exchanging the purchase rule and the continuation rule. The purchase-only column at the top instead fixes Bayesian continuations. Only the two prespecified unfamiliar laws individually determine advancement.
