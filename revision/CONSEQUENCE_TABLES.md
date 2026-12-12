# Consequence forecasts in simulation

Exploratory development. Brier scores are losses. Lost means no successful suffix exists after two commands of the selected plan. Success is measured on the entire selected plan.

## Walking

| Model | Familiar success (%) | Shifted Brier 1 | Brier 2 | Brier 3 | Lost (%) | Shifted success (%) |
|---|---:|---:|---:|---:|---:|---:|
| Fixed table | 51.56 | 0.29449 | 0.26552 | 0.20227 | 35.94 | 54.69 |
| Discrete filter | 75.00 | 0.27642 | 0.26710 | 0.22792 | 37.50 | 18.75 |
| Last sample ridge | 73.44 | 0.31814 | 0.25375 | 0.20379 | 39.06 | 45.31 |
| Log RMS ridge | 79.69 | 0.26034 | 0.26426 | 0.21291 | 35.94 | 43.75 |
| Full input ridge | 82.81 | 0.29716 | 0.31464 | 0.25481 | 34.38 | 40.62 |
| Direct GRU | 73.12 | 0.32995 | 0.30598 | 0.23366 | 51.56 | 17.81 |
| Direct GRU + embeddings | 70.94 | 0.31838 | 0.29437 | 0.22454 | 51.88 | 20.62 |
| Rollout | 67.19 | 0.30303 | 0.26126 | 0.22129 | 37.81 | 4.38 |
| Rollout + embeddings | 73.75 | 0.29931 | 0.24528 | 0.20579 | 38.12 | 9.38 |

### Shifted rollout with embeddings minus comparator

Mean with descriptive 95% interval. Negative loss differences and positive success differences favor the embedding rollout.

| Comparator | Brier 2 | Brier 3 | Success (points) |
|---|---:|---:|---:|
| Fixed table | -0.0202 [-0.0514, +0.0129] | +0.0035 [-0.0186, +0.0281] | -45.3125 [-54.3828, -36.2500] |
| Discrete filter | -0.0218 [-0.0534, +0.0112] | -0.0221 [-0.0389, +0.0007] | -9.3750 [-19.6953, +1.5625] |
| Full input ridge | -0.0694 [-0.1066, -0.0327] | -0.0490 [-0.0724, -0.0235] | -31.2500 [-41.8750, -19.3750] |
| Direct GRU | -0.0607 [-0.1115, -0.0062] | -0.0279 [-0.0702, +0.0161] | -8.4375 [-20.6250, +1.8750] |
| Direct GRU + embeddings | -0.0491 [-0.1038, +0.0068] | -0.0187 [-0.0579, +0.0193] | -11.2500 [-20.9375, -1.8750] |
| Rollout | -0.0160 [-0.0705, +0.0335] | -0.0155 [-0.0658, +0.0257] | +5.0000 [+0.3125, +11.2500] |
| Last sample ridge | -0.0085 [-0.0387, +0.0238] | +0.0020 [-0.0160, +0.0253] | -35.9375 [-43.7578, -27.8125] |
| Log RMS ridge | -0.0190 [-0.0542, +0.0165] | -0.0071 [-0.0287, +0.0169] | -34.3750 [-45.0000, -22.5000] |

### Success by physical setting (%)

| Setting | Split | Any feasible sequence | Fixed | Filter | Direct GRU | Rollout | Rollout + embeddings |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.020 | Familiar | 100.00 | 90.62 | 90.62 | 83.12 | 75.00 | 75.00 |
| 0.065 | Familiar | 100.00 | 12.50 | 59.38 | 63.12 | 59.38 | 72.50 |
| 0.035 | Shifted | 100.00 | 93.75 | 37.50 | 30.00 | 2.50 | 3.12 |
| 0.080 | Shifted | 93.75 | 15.62 | 0.00 | 5.62 | 6.25 | 15.62 |

## Pushing

| Model | Familiar success (%) | Shifted Brier 1 | Brier 2 | Brier 3 | Lost (%) | Shifted success (%) |
|---|---:|---:|---:|---:|---:|---:|
| Fixed table | 50.00 | 0.00893 | 0.09184 | 0.09840 | 0.00 | 50.00 |
| Discrete filter | 99.56 | 0.00074 | 0.08140 | 0.12194 | 0.00 | 55.32 |
| Full input ridge | 91.50 | 0.00631 | 0.09427 | 0.11191 | 0.00 | 55.76 |
| Direct GRU | 98.87 | 0.00121 | 0.08079 | 0.10623 | 7.81 | 58.96 |
| Direct GRU + embeddings | 98.66 | 0.00166 | 0.07916 | 0.10405 | 0.86 | 49.72 |
| Rollout | 98.89 | 0.00146 | 0.08031 | 0.10219 | 7.15 | 63.21 |
| Rollout + embeddings | 98.68 | 0.00136 | 0.07452 | 0.09429 | 9.59 | 65.43 |

### Shifted rollout with embeddings minus comparator

Mean with descriptive 95% interval. Negative loss differences and positive success differences favor the embedding rollout.

| Comparator | Brier 2 | Brier 3 | Success (points) |
|---|---:|---:|---:|
| Fixed table | -0.0173 [-0.0188, -0.0158] | -0.0041 [-0.0060, -0.0021] | +15.4297 [+11.4255, +19.5999] |
| Discrete filter | -0.0069 [-0.0077, -0.0061] | -0.0277 [-0.0295, -0.0258] | +10.1074 [+6.0251, +14.4143] |
| Full input ridge | -0.0198 [-0.0215, -0.0181] | -0.0176 [-0.0196, -0.0156] | +9.6680 [+5.5566, +14.0918] |
| Direct GRU | -0.0063 [-0.0093, -0.0035] | -0.0119 [-0.0140, -0.0104] | +6.4746 [-0.9180, +15.7231] |
| Direct GRU + embeddings | -0.0046 [-0.0062, -0.0033] | -0.0098 [-0.0112, -0.0085] | +15.7129 [+9.7461, +21.4553] |
| Rollout | -0.0058 [-0.0084, -0.0029] | -0.0079 [-0.0100, -0.0062] | +2.2168 [-2.7930, +7.5198] |

### Success by physical setting (%)

| Setting | Split | Any feasible sequence | Fixed | Filter | Direct GRU | Rollout | Rollout + embeddings |
|---|---|---:|---:|---:|---:|---:|---:|
| 0.80 kg / 0.14 | Familiar | 100.00 | 0.00 | 100.00 | 99.65 | 99.41 | 99.80 |
| 0.80 kg / 0.23 | Familiar | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 | 100.00 |
| 1.12 kg / 0.14 | Familiar | 100.00 | 100.00 | 99.02 | 97.42 | 97.46 | 96.02 |
| 1.12 kg / 0.23 | Familiar | 100.00 | 0.00 | 99.22 | 98.40 | 98.67 | 98.91 |
| 0.87 kg / 0.16 | Shifted | 100.00 | 0.00 | 22.85 | 74.96 | 52.50 | 67.03 |
| 0.73 kg / 0.25 | Shifted | 100.00 | 100.00 | 100.00 | 90.27 | 98.75 | 99.77 |
| 1.20 kg / 0.12 | Shifted | 100.00 | 100.00 | 98.44 | 55.08 | 89.84 | 85.27 |
| 1.04 kg / 0.20 | Shifted | 100.00 | 0.00 | 0.00 | 15.51 | 11.76 | 9.65 |

## Post hoc sensitivity

| Pulse physics grid | Prior range | Brier 2 | Brier 3 | Shifted success (%) |
|---|---|---:|---:|---:|
| 41 × 41 | Training bounds | 0.03692 | 0.04704 | 83.89 |
| 41 × 41 | Expanded | 0.03587 | 0.04597 | 88.87 |
| 81 × 81 | Training bounds | 0.03705 | 0.04718 | 83.74 |
| 81 × 81 | Expanded | 0.03605 | 0.04623 | 88.77 |

| Walking floor (s) | Predicted top success (%) | Actual (%) | Lost after two (%) | First successful rank when feasible | Modal choice (%) |
|---|---:|---:|---:|---:|---:|
| 0.020 | 94.96 | 75.00 | 3.12 | 1.47 | 100.00 |
| 0.065 | 68.31 | 72.50 | 11.88 | 1.79 | 95.62 |
| 0.035 | 91.01 | 3.12 | 19.38 | 4.82 | 99.38 |
| 0.080 | 67.53 | 15.62 | 56.88 | 13.95 | 79.38 |
