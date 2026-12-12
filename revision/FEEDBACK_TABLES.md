# One feedback update in simulation

All controllers keep the same first action per fit and start. Before and after refer to availability of the response to that action. Rescue and spoil rates use all shifted choices as denominator.

## Walking

| Controller | Familiar (%) | Shifted (%) | Rescued (%) | Spoiled (%) | No correction after two (%) | Changed plan (%) |
|---|---:|---:|---:|---:|---:|---:|
| Original plan | 73.75 | 9.38 | 0.00 | 0.00 | 38.12 | 0.00 |
| Prediction error | 67.81 | 5.94 | 0.31 | 3.75 | 37.50 | 20.00 |
| Observation only | 70.00 | 5.00 | 0.31 | 4.69 | 37.19 | 26.56 |
| Forecast only | 66.88 | 5.31 | 0.00 | 4.06 | 39.06 | 16.88 |
| Mismatched sensor | 68.44 | 10.31 | 2.19 | 1.25 | 40.31 | 17.19 |
| Zero error | 73.75 | 9.38 | 0.00 | 0.00 | 38.12 | 0.00 |
| Direct GRU | 92.81 | 47.19 | 43.44 | 5.62 | 35.31 | 99.69 |
| Action table | 89.06 | 55.62 | 50.62 | 4.38 | 32.50 | 100.00 |
| Ridge before | 84.38 | 41.25 | 38.75 | 6.88 | 35.62 | 99.06 |
| Ridge after | 92.19 | 40.31 | 38.12 | 7.19 | 31.87 | 97.81 |
| Discrete filter before | 75.00 | 20.31 | 18.75 | 7.81 | 38.12 | 99.69 |
| Discrete filter after | 75.00 | 20.31 | 18.75 | 7.81 | 38.12 | 99.69 |

### Differences in success, points and descriptive 95% intervals

| Prediction error minus comparator | Familiar | Shifted |
|---|---:|---:|
| Original plan | -5.94 [-16.88, +1.56] | -3.44 [-8.12, +0.00] |
| Mismatched sensor | -0.62 [-6.88, +5.62] | -4.38 [-9.38, -0.62] |
| Observation only | -2.19 [-6.56, +1.25] | +0.94 [-1.25, +4.38] |
| Forecast only | +0.94 [-6.25, +7.81] | +0.62 [-2.81, +4.69] |
| Direct GRU | -25.00 [-36.25, -15.00] | -41.25 [-47.81, -33.75] |
| Action table | -21.25 [-33.44, -8.44] | -49.69 [-57.50, -41.56] |
| Ridge before | -16.56 [-30.00, -2.50] | -35.31 [-45.31, -25.00] |
| Ridge after | -24.38 [-35.62, -13.12] | -34.38 [-45.00, -23.12] |
| Discrete filter before | -7.19 [-18.12, +3.44] | -14.38 [-24.06, -5.00] |
| Discrete filter after | -7.19 [-18.12, +3.44] | -14.38 [-24.06, -5.00] |

| Response gain using the same controller | Familiar | Shifted |
|---|---:|---:|
| Ridge | +7.81 [+0.00, +15.62] | -0.94 [-9.38, +6.88] |
| Discrete filter | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |

### Shifted settings

| Setting | Feasible (%) | Original plan | Prediction error | Action table | Direct GRU | Discrete filter after |
|---|---:|---:|---:|---:|---:|---:|
| 0.035 | 100.00 | 3.12 | 3.12 | 93.75 | 88.12 | 37.50 |
| 0.080 | 68.75 | 15.62 | 8.75 | 17.50 | 6.25 | 3.12 |

Among 320 paired choices, 240 failed despite a feasible suffix. The error update changed 31 of those, rescued 1 and spoiled 12 initial successes.

Post hoc mean within-setting AUROC was 0.571 over 10 of 10 setting-by-fit cells.

## Pushing

| Controller | Familiar (%) | Shifted (%) | Rescued (%) | Spoiled (%) | No correction after two (%) | Changed plan (%) |
|---|---:|---:|---:|---:|---:|---:|
| Original plan | 98.68 | 65.43 | 0.00 | 0.00 | 9.59 | 0.00 |
| Prediction error | 98.80 | 67.60 | 3.41 | 1.24 | 7.71 | 15.28 |
| Observation only | 98.70 | 66.49 | 2.22 | 1.15 | 9.09 | 7.09 |
| Forecast only | 98.68 | 64.40 | 0.57 | 1.59 | 8.06 | 9.99 |
| Mismatched sensor | 98.18 | 64.40 | 1.39 | 2.41 | 7.71 | 17.16 |
| Zero error | 98.68 | 65.43 | 0.00 | 0.00 | 9.59 | 0.00 |
| Direct GRU | 99.71 | 60.51 | 6.11 | 11.04 | 4.18 | 86.77 |
| Action table | 50.00 | 59.09 | 3.74 | 10.08 | 5.97 | 73.55 |
| Ridge before | 94.06 | 48.50 | 0.90 | 17.83 | 5.97 | 83.05 |
| Ridge after | 95.81 | 51.00 | 1.42 | 15.85 | 5.95 | 81.97 |
| Discrete filter before | 99.54 | 58.70 | 3.39 | 10.12 | 5.97 | 74.68 |
| Discrete filter after | 99.92 | 59.00 | 3.66 | 10.09 | 5.49 | 75.43 |
| Physics grid before | 86.55 | 86.86 | 29.00 | 7.58 | 2.32 | 89.56 |
| Physics grid after | 90.46 | 90.24 | 30.57 | 5.75 | 0.94 | 88.85 |

### Differences in success, points and descriptive 95% intervals

| Prediction error minus comparator | Familiar | Shifted |
|---|---:|---:|
| Original plan | +0.12 [+0.02, +0.25] | +2.17 [-1.14, +7.07] |
| Mismatched sensor | +0.62 [+0.31, +0.97] | +3.19 [+0.39, +8.04] |
| Observation only | +0.10 [+0.01, +0.21] | +1.10 [-0.57, +3.02] |
| Forecast only | +0.12 [+0.03, +0.24] | +3.19 [-0.24, +8.93] |
| Direct GRU | -0.91 [-1.38, -0.51] | +7.09 [+3.50, +11.18] |
| Action table | +48.80 [+48.28, +49.26] | +8.51 [+1.36, +16.76] |
| Ridge before | +4.74 [+3.32, +6.53] | +19.10 [+12.95, +26.50] |
| Ridge after | +2.99 [+2.23, +3.85] | +16.60 [+8.68, +25.33] |
| Discrete filter before | -0.74 [-1.18, -0.36] | +8.90 [+1.75, +17.15] |
| Discrete filter after | -1.12 [-1.61, -0.69] | +8.59 [+1.48, +16.86] |
| Physics grid before | +12.25 [+8.08, +16.87] | -19.26 [-25.38, -13.86] |
| Physics grid after | +8.34 [+5.45, +11.62] | -22.65 [-27.91, -17.27] |

| Response gain using the same controller | Familiar | Shifted |
|---|---:|---:|
| Ridge | +1.75 [+0.39, +3.75] | +2.50 [+0.30, +6.02] |
| Discrete filter | +0.38 [+0.15, +0.65] | +0.30 [+0.10, +0.56] |
| Physics grid | +3.91 [+2.37, +5.74] | +3.39 [+1.14, +6.74] |

### Shifted settings

| Setting | Feasible (%) | Original plan | Prediction error | Action table | Direct GRU | Discrete filter after | Physics grid after |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0.87 kg / 0.16 | 100.00 | 67.03 | 66.72 | 36.37 | 47.93 | 36.37 | 99.69 |
| 0.73 kg / 0.25 | 100.00 | 99.77 | 99.53 | 100.00 | 99.88 | 100.00 | 80.70 |
| 1.20 kg / 0.12 | 100.00 | 85.27 | 86.45 | 100.00 | 89.57 | 99.65 | 96.21 |
| 1.04 kg / 0.20 | 100.00 | 9.65 | 17.70 | 0.00 | 4.65 | 0.00 | 84.38 |

Among 10,240 paired choices, 3,540 failed despite a feasible suffix. The error update changed 822 of those, rescued 349 and spoiled 127 initial successes.

Post hoc mean within-setting AUROC was 0.493 over 18 of 20 setting-by-fit cells.

