# Hybrid development results

Net utility per 100 starts with a five-point pulse charge. Rates are percentages. Paired differences in points include descriptive 95% intervals. The known-law model still uses a finite prior.

## Fixed pulse with known physics

Fresh noise on four reused settings. Intervals condition on those settings.

| Contrast | Paired utility difference |
|---|---:|
| Observe versus mask the same pulse | +8.84 [+4.89, +11.94] |
| Masked pulse versus no pulse | -5.27 [-6.81, -3.17] |
| Observed pulse versus no pulse | +3.56 [+1.56, +5.59] |

## Inside, calibrated drag

| Predictor | Distance RMSE (mm) | Never | Always | Selective | Probe rate | Same known-law continuations |
|---|---:|---:|---:|---:|---:|---:|
| Coulomb | 24.923 | 89.65 | 89.06 | 89.44 | 38.59 | 93.30 |
| Fitted scalar | 0.000 | 95.04 | 90.62 | 93.43 | 39.96 | 93.43 |
| Residual | 0.295 | 94.88 | 90.62 | 93.67 | 39.06 | 93.59 |
| Residual + JEPA | 0.312 | 95.00 | 90.74 | 93.84 | 38.91 | 93.64 |
| Known law | 0.000 | 95.04 | 90.62 | 93.43 | 39.96 | 93.43 |

| Hybrid minus comparator | Own continuations | Same known-law continuations |
|---|---:|---:|
| Coulomb | +4.40 [+1.53, +8.11] | +0.34 [-1.95, +2.59] |
| Fitted scalar | +0.40 [-0.02, +1.01] | +0.21 [-0.16, +0.70] |
| Residual | +0.16 [-0.11, +0.73] | +0.05 [-0.13, +0.26] |
| Known law | +0.40 [-0.02, +1.01] | +0.21 [-0.16, +0.70] |

Hybrid minus always +3.09 [+1.59, +4.55]. Hybrid minus never -1.16 [-2.73, +0.21]. Using the sensor on selected probes contributed +3.16 [+1.17, +5.59] across all starts.

### Post hoc range extension

| Predictor | Never | Always | Selective | Probe rate | Change from original grid |
|---|---:|---:|---:|---:|
| Coulomb | 89.10 | 89.73 | 91.36 | 59.49 | +1.92 [-0.28, +4.83] |
| Fitted scalar | 92.81 | 90.55 | 92.43 | 61.48 | -1.00 [-3.65, +2.05] |
| Residual | 92.58 | 90.78 | 92.72 | 60.47 | -0.95 [-3.64, +2.18] |
| Residual + JEPA | 92.54 | 90.78 | 92.72 | 60.35 | -1.11 [-3.76, +1.97] |
| Known law | 92.81 | 90.55 | 92.43 | 61.48 | -1.00 [-3.65, +2.05] |

### Post hoc crossed comparison

N and W mean the original and extended grids. The first letter selects the pulse decision and the second selects the subsequent commands.

| Predictor | NN | NW | WN | WW | Decision contribution | Continuation contribution |
|---|---:|---:|---:|---:|---:|---:|
| Coulomb | 89.44 | 89.79 | 90.62 | 91.36 | +1.38 [-0.71, +4.13] | +0.55 [-0.29, +1.62] |
| Fitted scalar | 93.43 | 92.53 | 92.12 | 92.43 | -0.71 [-2.73, +1.19] | -0.29 [-1.62, +1.37] |
| Residual | 93.67 | 92.77 | 92.25 | 92.72 | -0.74 [-2.87, +1.28] | -0.21 [-1.45, +1.41] |
| Residual + JEPA | 93.84 | 92.82 | 92.37 | 92.72 | -0.78 [-2.91, +1.24] | -0.33 [-1.52, +1.19] |
| Known law | 93.43 | 92.53 | 92.12 | 92.43 | -0.71 [-2.73, +1.19] | -0.29 [-1.62, +1.37] |

## Outside, calibrated drag

| Predictor | Distance RMSE (mm) | Never | Always | Selective | Probe rate | Same known-law continuations |
|---|---:|---:|---:|---:|---:|---:|
| Coulomb | 63.715 | 75.74 | 76.09 | 80.87 | 24.10 | 65.67 |
| Fitted scalar | 0.000 | 57.85 | 79.69 | 59.71 | 16.72 | 59.71 |
| Residual | 3.595 | 57.70 | 79.61 | 59.16 | 15.98 | 59.32 |
| Residual + JEPA | 7.459 | 57.70 | 79.69 | 59.22 | 15.51 | 59.34 |
| Known law | 0.000 | 57.85 | 79.69 | 59.71 | 16.72 | 59.71 |

| Hybrid minus comparator | Own continuations | Same known-law continuations |
|---|---:|---:|
| Coulomb | -21.64 [-38.61, -6.18] | -6.33 [-15.98, +0.54] |
| Fitted scalar | -0.49 [-1.35, +0.07] | -0.37 [-1.19, +0.14] |
| Residual | +0.06 [-0.14, +0.30] | +0.02 [-0.16, +0.21] |
| Known law | -0.49 [-1.35, +0.07] | -0.37 [-1.19, +0.14] |

Hybrid minus always -20.46 [-35.82, -6.76]. Hybrid minus never +1.53 [+0.13, +3.37]. Using the sensor on selected probes contributed +1.84 [+0.39, +3.91] across all starts.

### Post hoc range extension

| Predictor | Never | Always | Selective | Probe rate | Change from original grid |
|---|---:|---:|---:|---:|
| Coulomb | 84.65 | 83.71 | 89.02 | 39.18 | +8.15 [-0.46, +18.16] |
| Fitted scalar | 90.00 | 89.53 | 95.59 | 42.19 | +35.87 [+20.41, +52.23] |
| Residual | 90.20 | 88.24 | 95.05 | 41.91 | +35.89 [+20.61, +51.99] |
| Residual + JEPA | 90.23 | 87.11 | 94.66 | 41.91 | +35.44 [+20.35, +51.47] |
| Known law | 90.00 | 89.53 | 95.59 | 42.19 | +35.87 [+20.41, +52.23] |

### Post hoc crossed comparison

N and W mean the original and extended grids. The first letter selects the pulse decision and the second selects the subsequent commands.

| Predictor | NN | NW | WN | WW | Decision contribution | Continuation contribution |
|---|---:|---:|---:|---:|---:|---:|
| Coulomb | 80.87 | 86.61 | 82.81 | 89.02 | +2.18 [+0.06, +4.53] | +5.98 [-2.79, +16.25] |
| Fitted scalar | 59.71 | 91.31 | 67.77 | 95.59 | +6.17 [+1.96, +11.45] | +29.71 [+15.90, +44.84] |
| Residual | 59.16 | 91.23 | 66.30 | 95.05 | +5.48 [+1.33, +10.66] | +30.41 [+16.52, +45.65] |
| Residual + JEPA | 59.22 | 91.22 | 66.30 | 94.66 | +5.26 [+1.05, +10.43] | +30.18 [+16.33, +45.43] |
| Known law | 59.71 | 91.31 | 67.77 | 95.59 | +6.17 [+1.96, +11.45] | +29.71 [+15.90, +44.84] |

## Outside, double drag

| Predictor | Distance RMSE (mm) | Never | Always | Selective | Probe rate | Same known-law continuations |
|---|---:|---:|---:|---:|---:|---:|
| Coulomb | 94.661 | 56.56 | 73.52 | 60.47 | 27.30 | 68.48 |
| Fitted scalar | 31.191 | 66.60 | 80.20 | 69.30 | 18.59 | 73.64 |
| Residual | 33.928 | 66.76 | 80.16 | 69.23 | 17.81 | 73.56 |
| Residual + JEPA | 36.760 | 66.72 | 80.08 | 69.13 | 17.30 | 73.63 |
| Known law | 0.000 | 72.77 | 57.34 | 75.70 | 21.17 | 75.70 |

| Hybrid minus comparator | Own continuations | Same known-law continuations |
|---|---:|---:|
| Coulomb | +8.66 [-6.21, +23.40] | +5.15 [+0.19, +11.95] |
| Fitted scalar | -0.17 [-0.61, +0.09] | -0.01 [-0.36, +0.28] |
| Residual | -0.09 [-0.40, +0.05] | +0.06 [-0.03, +0.29] |
| Known law | -6.56 [-14.08, -1.33] | -2.07 [-5.44, +0.25] |

Hybrid minus always -10.94 [-23.36, -0.66]. Hybrid minus never +2.42 [-0.10, +5.94]. Using the sensor on selected probes contributed +2.73 [+1.09, +4.92] across all starts.

### Post hoc range extension

| Predictor | Never | Always | Selective | Probe rate | Change from original grid |
|---|---:|---:|---:|---:|
| Coulomb | 70.20 | 82.97 | 75.72 | 45.04 | +15.25 [+6.09, +25.79] |
| Fitted scalar | 78.16 | 89.26 | 85.55 | 46.05 | +16.24 [+2.99, +30.06] |
| Residual | 77.77 | 89.41 | 84.58 | 45.04 | +15.36 [+1.77, +29.44] |
| Residual + JEPA | 77.70 | 87.15 | 84.34 | 44.53 | +15.20 [+1.42, +29.33] |
| Known law | 88.63 | 92.77 | 94.29 | 47.03 | +18.59 [+7.34, +31.38] |

### Post hoc crossed comparison

N and W mean the original and extended grids. The first letter selects the pulse decision and the second selects the subsequent commands.

| Predictor | NN | NW | WN | WW | Decision contribution | Continuation contribution |
|---|---:|---:|---:|---:|---:|---:|
| Coulomb | 60.47 | 72.62 | 62.67 | 75.72 | +2.65 [-0.18, +6.29] | +12.60 [+4.22, +22.72] |
| Fitted scalar | 69.30 | 80.28 | 72.58 | 85.55 | +4.27 [+1.26, +7.59] | +11.97 [-0.84, +25.43] |
| Residual | 69.23 | 79.73 | 72.83 | 84.58 | +4.22 [+1.28, +7.51] | +11.13 [-1.95, +24.82] |
| Residual + JEPA | 69.13 | 79.60 | 72.54 | 84.34 | +4.07 [+1.08, +7.36] | +11.13 [-2.23, +24.84] |
| Known law | 75.70 | 90.66 | 66.87 | 94.29 | -2.60 [-6.47, +0.78] | +21.19 [+10.53, +33.42] |

## Outside, zero drag

| Predictor | Distance RMSE (mm) | Never | Always | Selective | Probe rate | Same known-law continuations |
|---|---:|---:|---:|---:|---:|---:|
| Coulomb | 0.000 | 76.17 | 69.61 | 77.86 | 22.58 | 77.86 |
| Fitted scalar | 63.715 | 49.18 | 69.92 | 49.93 | 14.69 | 76.18 |
| Residual | 60.900 | 52.30 | 69.96 | 53.01 | 14.10 | 76.05 |
| Residual + JEPA | 58.143 | 52.23 | 69.80 | 53.05 | 13.95 | 75.90 |
| Known law | 0.000 | 76.17 | 69.61 | 77.86 | 22.58 | 77.86 |

| Hybrid minus comparator | Own continuations | Same known-law continuations |
|---|---:|---:|
| Coulomb | -24.80 [-38.91, -11.59] | -1.95 [-4.68, +1.49] |
| Fitted scalar | +3.12 [-0.41, +8.52] | -0.28 [-0.77, +0.03] |
| Residual | +0.05 [-0.34, +0.42] | -0.15 [-0.56, +0.03] |
| Known law | -24.80 [-38.91, -11.59] | -1.95 [-4.68, +1.49] |

Hybrid minus always -16.75 [-30.55, -4.60]. Hybrid minus never +0.83 [-0.38, +2.33]. Using the sensor on selected probes contributed +1.88 [+0.43, +4.02] across all starts.

### Post hoc range extension

| Predictor | Never | Always | Selective | Probe rate | Change from original grid |
|---|---:|---:|---:|---:|
| Coulomb | 86.21 | 78.95 | 88.59 | 35.20 | +10.74 [+2.05, +21.34] |
| Fitted scalar | 79.69 | 75.08 | 80.98 | 38.16 | +31.05 [+14.82, +47.50] |
| Residual | 80.04 | 75.27 | 81.49 | 38.91 | +28.49 [+13.56, +44.45] |
| Residual + JEPA | 80.47 | 77.15 | 82.08 | 38.16 | +29.02 [+13.94, +44.88] |
| Known law | 86.21 | 78.95 | 88.59 | 35.20 | +10.74 [+2.05, +21.34] |

### Post hoc crossed comparison

N and W mean the original and extended grids. The first letter selects the pulse decision and the second selects the subsequent commands.

| Predictor | NN | NW | WN | WW | Decision contribution | Continuation contribution |
|---|---:|---:|---:|---:|---:|---:|
| Coulomb | 77.86 | 88.21 | 77.89 | 88.59 | +0.21 [-1.03, +1.74] | +10.53 [+1.82, +21.35] |
| Fitted scalar | 49.93 | 80.63 | 54.85 | 80.98 | +2.63 [-0.55, +6.76] | +28.42 [+13.01, +43.93] |
| Residual | 53.01 | 80.66 | 56.65 | 81.49 | +2.24 [-0.73, +6.04] | +26.25 [+12.17, +41.64] |
| Residual + JEPA | 53.05 | 81.18 | 56.41 | 82.08 | +2.13 [-0.82, +5.78] | +26.89 [+12.67, +42.40] |
| Known law | 77.86 | 88.21 | 77.89 | 88.59 | +0.21 [-1.03, +1.74] | +10.53 [+1.82, +21.35] |

