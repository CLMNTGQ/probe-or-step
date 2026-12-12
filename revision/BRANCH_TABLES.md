# Three interventions in simulation

Net utility is 100 times success minus five points when taking the extra action. Differences are points with paired descriptive 95% intervals. Frequencies are percentages on shifted settings.

## Walking

| Controller | Familiar net | Shifted net | JEPA minus row, shifted | Keep | Correct | Extra |
|---|---:|---:|---:|---:|---:|---:|
| Keep | 73.75 | 9.38 | +23.05 [+11.56, +33.77] | — | — | — |
| Correct | 92.19 | 40.31 | -7.89 [-14.78, -1.97] | — | — | — |
| Extra movement | 63.75 | 5.94 | +26.48 [+15.00, +37.48] | — | — | — |
| Extra, sensor hidden | 63.75 | 5.62 | +26.80 [+15.70, +37.59] | — | — | — |
| Training-best fixed choice | 92.19 | 40.31 | -7.89 [-14.78, -1.97] | 0.00 | 100.00 | 0.00 |
| Ridge selector | 82.58 | 34.92 | -2.50 [-9.75, +5.16] | 38.75 | 53.44 | 7.81 |
| Discrete Bayesian selector | 93.12 | 41.88 | -9.45 [-17.09, -2.56] | 10.00 | 90.00 | 0.00 |
| Direct GRU | 92.00 | 35.69 | -3.27 [-8.59, +1.08] | 8.12 | 86.88 | 5.00 |
| Direct GRU + embeddings | 90.36 | 33.25 | -0.83 [-4.08, +2.39] | 7.19 | 82.81 | 10.00 |
| Rollout | 91.97 | 34.72 | -2.30 [-7.14, +2.16] | 14.06 | 80.31 | 5.62 |
| Rollout + embeddings | 92.36 | 32.42 | — | 5.62 | 80.31 | 14.06 |
| Same choices, extra sensor hidden | 92.36 | 33.67 | -1.25 [-4.69, +1.25] | — | — | — |
| Same scores, extra disabled | 93.44 | 39.38 | -6.95 [-13.28, -1.66] | — | — | — |
| Hindsight over three branches | 97.42 | 52.55 | -20.12 [-29.44, -11.17] | — | — | — |

| Shifted setting | Keep | Correct | Sensor hidden | Extra | JEPA |
|---|---:|---:|---:|---:|---:|
| 0.035 | 3.12 | 71.88 | 10.62 | 8.12 | 58.41 |
| 0.080 | 15.62 | 8.75 | 0.63 | 3.75 | 6.44 |

| Comparison at fixed intervention | Familiar | Shifted |
|---|---:|---:|
| Extra hidden minus correct | -28.44 [-39.38, -19.06] | -34.69 [-45.62, -23.75] |
| Extra informed minus hidden | +0.00 [-6.25, +6.25] | +0.31 [-4.38, +4.38] |
| Extra informed minus correct | -28.44 [-39.38, -17.50] | -34.38 [-45.62, -22.19] |

The JEPA selector used the extra action on 45 of 320 paired choices under shift. On those choices, the extra measurement changed the outcome in both directions. Rescued plans numbered 1 and spoiled plans numbered 5.

## Pushing

| Controller | Familiar net | Shifted net | JEPA minus row, shifted | Keep | Correct | Extra |
|---|---:|---:|---:|---:|---:|---:|
| Keep | 98.68 | 65.43 | -3.95 [-6.74, -1.47] | — | — | — |
| Correct | 95.81 | 51.00 | +10.48 [+5.68, +15.50] | — | — | — |
| Extra movement | 93.39 | 47.57 | +13.91 [+5.98, +22.57] | — | — | — |
| Extra, sensor hidden | 90.81 | 61.79 | -0.31 [-6.29, +5.82] | — | — | — |
| Training-best fixed choice | 98.68 | 65.43 | -3.95 [-6.74, -1.47] | 100.00 | 0.00 | 0.00 |
| Ridge selector | 98.82 | 63.50 | -2.02 [-5.01, +0.61] | 71.64 | 25.74 | 2.62 |
| Discrete Bayesian selector | 98.86 | 64.18 | -2.70 [-6.31, +0.57] | 94.08 | 4.91 | 1.01 |
| Direct GRU | 97.88 | 54.66 | +6.82 [+2.06, +12.52] | 41.61 | 57.42 | 0.97 |
| Direct GRU + embeddings | 98.76 | 59.07 | +2.41 [-0.69, +7.19] | 53.54 | 43.15 | 3.30 |
| Rollout | 98.94 | 61.96 | -0.48 [-3.47, +1.69] | 73.13 | 25.47 | 1.40 |
| Rollout + embeddings | 98.90 | 61.48 | — | 72.83 | 23.97 | 3.19 |
| Same choices, extra sensor hidden | 98.61 | 61.49 | -0.01 [-0.11, +0.11] | — | — | — |
| Same scores, extra disabled | 98.90 | 62.09 | -0.61 [-1.07, -0.23] | — | — | — |
| Hindsight over three branches | 99.54 | 74.53 | -13.05 [-19.15, -7.04] | — | — | — |
| Physics grid, no extra action | 90.46 | 90.24 | -28.76 [-33.89, -23.29] | — | — | — |

| Shifted setting | Keep | Correct | Sensor hidden | Extra | JEPA |
|---|---:|---:|---:|---:|---:|
| 0.87 kg / 0.16 | 67.03 | 34.02 | 92.15 | 85.86 | 54.85 |
| 0.73 kg / 0.25 | 99.77 | 100.00 | 95.00 | 58.05 | 99.77 |
| 1.20 kg / 0.12 | 85.27 | 69.96 | 64.96 | 50.51 | 84.63 |
| 1.04 kg / 0.20 | 9.65 | 0.00 | -4.96 | -4.14 | 6.68 |

| Comparison at fixed intervention | Familiar | Shifted |
|---|---:|---:|
| Extra hidden minus correct | -5.00 [-5.20, -4.80] | +10.79 [+4.74, +16.84] |
| Extra informed minus hidden | +2.58 [+1.87, +3.37] | -14.22 [-19.02, -6.62] |
| Extra informed minus correct | -2.42 [-3.13, -1.64] | -3.43 [-8.44, +1.18] |

The JEPA selector used the extra action on 327 of 10,240 paired choices under shift. On those choices, the extra measurement changed the outcome in both directions. Rescued plans numbered 7 and spoiled plans numbered 8.

## Post hoc physical grid on pushing

| Split | No extra | Extra hidden | Extra informed | Sensor gain | Extra informed minus no extra |
|---|---:|---:|---:|---:|---:|
| familiar | 90.46 | 88.98 | 94.00 | +5.02 [+2.35, +7.29] | +3.54 [+0.61, +6.93] |
| shift | 90.24 | 85.40 | 92.96 | +7.56 [+3.88, +10.36] | +2.71 [+0.93, +4.47] |

| Shifted mass / friction | No extra | Hidden | Informed | Net gain |
|---|---:|---:|---:|---:|
| 0.87 kg / 0.16 | 99.69 | 94.26 | 95.00 | -4.69 |
| 0.73 kg / 0.25 | 80.70 | 76.91 | 93.95 | +13.24 |
| 1.20 kg / 0.12 | 96.21 | 89.10 | 93.48 | -2.73 |
| 1.04 kg / 0.20 | 84.38 | 81.33 | 89.41 | +5.04 |
