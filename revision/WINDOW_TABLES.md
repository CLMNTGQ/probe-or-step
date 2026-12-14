# When does access change a refusal into a purchase?

Exploratory simulation · [Interpretation](WINDOW.md) · [Design](WINDOW_DESIGN.md) · [All curves](window_curves.csv.gz)

Entries with ± give the mean and one descriptive standard error across starts. Percentages and points use a 0–100 scale. Families share starts. The two operating points are 1 cm for walking and 4.5 cm for pushing. All direct comparisons hold the initial movement fixed. A paid motion costs five points.

![Validation curves](window.png)

## Paired planner at the original goals

| Task · split · family | Starts | Pairs | Switch % | Perfect switch % | Refusal % | Buy blind % | Net access gain, pt |
|---|---:|---:|---:|---:|---:|---:|---:|
| Walking · val · pooled | 32 | 64 | 1.56 ± 1.56 | 4.69 ± 2.62 | 65.62 ± 7.59 | 32.81 ± 7.65 | 0.70 ± 0.70 |
| Walking · val · 80 ms | 32 | 32 | 3.12 ± 3.12 | 9.38 ± 5.24 | 56.25 ± 8.91 | 40.62 ± 8.82 | 1.41 ± 1.41 |
| Walking · val · 35 ms | 32 | 32 | 0.00 ± 0.00 | 0.00 ± 0.00 | 75.00 ± 7.78 | 25.00 ± 7.78 | 0.00 ± 0.00 |
| Pushing · val · pooled | 256 | 512 | 7.23 ± 1.10 | 8.01 ± 1.18 | 90.62 ± 1.31 | 2.15 ± 0.69 | 3.04 ± 0.47 |
| Pushing · val · Reverse × 0.50 | 256 | 256 | 14.45 ± 2.20 | 14.45 ± 2.20 | 82.81 ± 2.36 | 2.73 ± 1.02 | 6.08 ± 0.94 |
| Pushing · val · Quadratic 3.2 | 256 | 256 | 0.00 ± 0.00 | 1.56 ± 0.78 | 98.44 ± 0.78 | 1.56 ± 0.78 | 0.00 ± 0.00 |
| Walking · fit · pooled | 32 | 64 | 0.00 ± 0.00 | 0.00 ± 0.00 | 89.06 ± 4.88 | 10.94 ± 4.88 | 0.00 ± 0.00 |
| Walking · fit · 65 ms | 32 | 32 | 0.00 ± 0.00 | 0.00 ± 0.00 | 90.62 ± 5.24 | 9.38 ± 5.24 | 0.00 ± 0.00 |
| Walking · fit · 50 ms | 32 | 32 | 0.00 ± 0.00 | 0.00 ± 0.00 | 87.50 ± 5.94 | 12.50 ± 5.94 | 0.00 ± 0.00 |
| Pushing · fit · pooled | 512 | 1024 | 7.23 ± 0.78 | 9.28 ± 0.88 | 90.43 ± 0.93 | 2.34 ± 0.58 | 2.08 ± 0.25 |
| Pushing · fit · Reverse × 0.65 | 512 | 512 | 14.45 ± 1.56 | 18.16 ± 1.71 | 83.01 ± 1.66 | 2.54 ± 0.70 | 4.17 ± 0.50 |
| Pushing · fit · Quadratic 2.4 | 512 | 512 | 0.00 ± 0.00 | 0.39 ± 0.28 | 97.85 ± 0.64 | 2.15 ± 0.64 | 0.00 ± 0.00 |

A switch, refusal with access and purchase without access partition the paired cases. The perfect column replaces only the sensor. Access gain includes improvements to paid moves that would also be chosen blind. See [full results](window.json) for direction counts as rates, unreachable cases and gain restricted to switches with the full denominator.

## How many paired intervals can overlap?

| Task · split · family | Pairs | Bit at goal | Bit ever | Bit max together | Perfect at goal | Perfect ever | Perfect max together |
|---|---:|---:|---:|---:|---:|---:|---:|
| Walking · val · pooled | 64 | 1 | 7 | 2 | 3 | 18 | 4 |
| Walking · val · 80 ms | 32 | 1 | 7 | 2 | 3 | 12 | 3 |
| Walking · val · 35 ms | 32 | 0 | 0 | 0 | 0 | 6 | 3 |
| Pushing · val · pooled | 512 | 37 | 116 | 55 | 41 | 153 | 61 |
| Pushing · val · Reverse × 0.50 | 256 | 37 | 114 | 54 | 37 | 123 | 54 |
| Pushing · val · Quadratic 3.2 | 256 | 0 | 2 | 2 | 4 | 30 | 9 |
| Walking · fit · pooled | 64 | 0 | 10 | 3 | 0 | 16 | 6 |
| Walking · fit · 65 ms | 32 | 0 | 4 | 1 | 0 | 6 | 2 |
| Walking · fit · 50 ms | 32 | 0 | 6 | 2 | 0 | 10 | 5 |
| Pushing · fit · pooled | 1024 | 74 | 188 | 100 | 95 | 282 | 126 |
| Pushing · fit · Reverse × 0.65 | 512 | 74 | 188 | 100 | 93 | 241 | 122 |
| Pushing · fit · Quadratic 2.4 | 512 | 0 | 0 | 0 | 2 | 41 | 7 |

Ever counts nonempty intervals. Subtract from pairs for empty intervals. The maximum is over a single shared tolerance per row, computed separately for each channel. Family maxima need not coincide. No tolerance was selected from these curves.

## Why is a purchase impossible at every tolerance?

| Task · split · family | Pairs | Shared direct | Shared probe | Late direct | Perfect only | Bit possible |
|---|---:|---:|---:|---:|---:|---:|
| Walking · val · pooled | 64 | 17 | 23 | 6 | 11 | 7 |
| Walking · val · 80 ms | 32 | 3 | 17 | 0 | 5 | 7 |
| Walking · val · 35 ms | 32 | 14 | 6 | 6 | 6 | 0 |
| Pushing · val · pooled | 512 | 131 | 180 | 48 | 37 | 116 |
| Pushing · val · Reverse × 0.50 | 256 | 49 | 59 | 25 | 9 | 114 |
| Pushing · val · Quadratic 3.2 | 256 | 82 | 121 | 23 | 28 | 2 |
| Walking · fit · pooled | 64 | 33 | 11 | 4 | 6 | 10 |
| Walking · fit · 65 ms | 32 | 18 | 8 | 0 | 2 | 4 |
| Walking · fit · 50 ms | 32 | 15 | 3 | 4 | 4 | 6 |
| Pushing · fit · pooled | 1024 | 310 | 357 | 75 | 94 | 188 |
| Pushing · fit · Reverse × 0.65 | 512 | 125 | 118 | 28 | 53 | 188 |
| Pushing · fit · Quadratic 2.4 | 512 | 185 | 239 | 47 | 41 | 0 |

Post hoc partition. Let s be the earliest radius at which either probe allows a successful continuation in each world. First count a shared direct continuation by s. Among the remaining pairs count a shared blind probe plan by s. For other empty perfect intervals the direct option first succeeds in either world only at or after a common plan already exists. The last two columns have a nonempty perfect interval. Only the last has a nonempty interval using the available bit. This ordering assigns ties once.

## Direct decisions transferred from training

| Task · split · family | Single % | Family % | Family + state % | Gain vs family, pt | Gain vs single, pt | Disjoint optima % |
|---|---:|---:|---:|---:|---:|---:|
| Walking · val · pooled | 55.47 ± 4.73 | 55.47 ± 4.73 | 50.00 ± 5.50 | -5.47 ± 4.59 | -5.47 ± 4.59 | 100.0 |
| Walking · val · 80 ms | 39.06 ± 4.88 | 39.06 ± 4.88 | 34.38 ± 4.16 | -4.69 ± 3.45 | -4.69 ± 3.45 | 100.0 |
| Walking · val · 35 ms | 71.88 ± 5.47 | 71.88 ± 5.47 | 65.62 ± 7.25 | -6.25 ± 7.36 | -6.25 ± 7.36 | 100.0 |
| Pushing · val · pooled | 30.86 ± 2.22 | 30.86 ± 2.22 | 32.52 ± 2.33 | 1.66 ± 1.00 | 1.66 ± 1.00 | 50.0 |
| Pushing · val · Reverse × 0.50 | 30.08 ± 2.14 | 30.08 ± 2.14 | 31.05 ± 2.25 | 0.98 ± 0.58 | 0.98 ± 0.58 | 100.0 |
| Pushing · val · Quadratic 3.2 | 31.64 ± 2.75 | 31.64 ± 2.75 | 33.98 ± 2.47 | 2.34 ± 1.89 | 2.34 ± 1.89 | 0.0 |
| Walking · fit · pooled | 67.19 ± 6.29 | 63.28 ± 6.15 | 68.75 ± 6.25 | 5.47 ± 3.32 | 1.56 ± 3.36 | 100.0 |
| Walking · fit · 65 ms | 60.94 ± 6.64 | 60.94 ± 6.64 | 65.62 ± 6.90 | 4.69 ± 6.09 | 4.69 ± 6.09 | 100.0 |
| Walking · fit · 50 ms | 73.44 ± 6.73 | 65.62 ± 6.90 | 71.88 ± 6.71 | 6.25 ± 2.97 | -1.56 ± 2.74 | 100.0 |
| Pushing · fit · pooled | 31.40 ± 1.67 | 30.42 ± 1.67 | 29.44 ± 1.78 | -0.98 ± 0.58 | -1.95 ± 1.02 | 62.5 |
| Pushing · fit · Reverse × 0.65 | 30.18 ± 1.59 | 30.18 ± 1.59 | 28.32 ± 1.75 | -1.86 ± 1.10 | -1.86 ± 1.10 | 100.0 |
| Pushing · fit · Quadratic 2.4 | 32.62 ± 2.00 | 30.66 ± 1.98 | 30.57 ± 1.91 | -0.10 ± 0.63 | -2.05 ± 1.41 | 25.0 |

Disjoint refers to the sets of training-optimal continuations across hidden states. The pooled check requires disjoint sets for both families. The prehistory is identical within each balanced pair, so pre-probe decoding is 50% by construction. Fit uses four held-out folds.

## Additional direct diagnostics and design failures

| Task · split · family | Radii checked | Reoptimized in family, pt | Reoptimized per pair, pt | Failed checks at original goal |
|---|---:|---:|---:|---:|
| Walking · val · pooled | 3310 | 2.34 | 0.78 | switch, gain |
| Pushing · val · pooled | 46481 | 0.59 | 4.00 | switch, gain, different |
| Walking · fit · pooled | 3929 | 3.91 | 1.56 | switch, gain |
| Pushing · fit · pooled | 96021 | 0.49 | 4.93 | switch, gain, different |

Both extra gains compare the optimum with and without the true state at the same information level on the evaluation bank. They are retrospective. Radii checked includes zero, distinct finite errors and no extra midpoints. Only the two pooled validation rows determine the development decision.

## Rules based on public information at the original goals

| Task · split · family | Rule | Buy % | Switch % | Redirect % | Denied, pt | Allowed, pt | Access, pt | Sensor, pt | Motion, pt |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Walking · val · pooled | local | 28.12 ± 7.76 | 1.56 ± 1.56 | 0.00 ± 0.00 | 64.30 ± 3.55 | 64.22 ± 3.17 | -0.08 ± 1.13 | 0.00 ± 1.12 | -0.08 ± 0.08 |
| Walking · val · pooled | frequency | 12.50 ± 3.89 | 0.00 ± 0.00 | 0.00 ± 0.00 | 65.00 ± 3.36 | 65.00 ± 3.36 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| Walking · val · pooled | cell | 75.00 ± 4.49 | 12.50 ± 3.89 | 0.00 ± 0.00 | 73.44 ± 2.51 | 73.59 ± 2.11 | 0.16 ± 1.35 | 0.78 ± 0.78 | -0.62 ± 1.14 |
| Walking · val · 80 ms | local | 28.12 ± 8.08 | 3.12 ± 3.12 | 0.00 ± 0.00 | 40.94 ± 3.26 | 42.34 ± 2.90 | 1.41 ± 1.58 | 1.56 ± 1.56 | -0.16 ± 0.16 |
| Walking · val · 80 ms | frequency | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 40.62 ± 4.16 | 40.62 ± 4.16 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| Walking · val · 80 ms | cell | 100.00 ± 0.00 | 25.00 ± 7.78 | 0.00 ± 0.00 | 52.50 ± 4.31 | 52.81 ± 3.96 | 0.31 ± 2.69 | 1.56 ± 1.56 | -1.25 ± 2.28 |
| Walking · val · 35 ms | local | 28.12 ± 8.08 | 0.00 ± 0.00 | 0.00 ± 0.00 | 87.66 ± 4.36 | 86.09 ± 4.55 | -1.56 ± 1.56 | -1.56 ± 1.56 | 0.00 ± 0.00 |
| Walking · val · 35 ms | frequency | 25.00 ± 7.78 | 0.00 ± 0.00 | 0.00 ± 0.00 | 89.38 ± 4.21 | 89.38 ± 4.21 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| Walking · val · 35 ms | cell | 50.00 ± 8.98 | 0.00 ± 0.00 | 0.00 ± 0.00 | 94.38 ± 2.22 | 94.38 ± 2.22 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| Pushing · val · pooled | local | 34.18 ± 2.36 | 15.04 ± 1.54 | 1.37 ± 0.58 | 72.19 ± 2.22 | 72.87 ± 2.11 | 0.69 ± 0.77 | 1.14 ± 0.60 | -0.46 ± 0.72 |
| Pushing · val · pooled | frequency | 37.50 ± 2.60 | 12.50 ± 1.36 | 0.00 ± 0.00 | 39.28 ± 2.46 | 38.20 ± 2.23 | -1.07 ± 1.04 | -0.06 ± 1.06 | -1.02 ± 0.53 |
| Pushing · val · pooled | cell | 25.00 ± 1.57 | 12.50 ± 1.36 | 0.00 ± 0.00 | 42.73 ± 2.67 | 43.43 ± 2.69 | 0.69 ± 0.61 | 1.02 ± 0.41 | -0.33 ± 0.45 |
| Pushing · val · Reverse × 0.50 | local | 32.81 ± 2.94 | 19.14 ± 2.46 | 1.95 ± 0.87 | 64.16 ± 2.56 | 64.78 ± 2.50 | 0.62 ± 1.02 | 0.80 ± 0.73 | -0.18 ± 0.98 |
| Pushing · val · Reverse × 0.50 | frequency | 25.00 ± 2.71 | 0.00 ± 0.00 | 0.00 ± 0.00 | 33.52 ± 2.28 | 33.52 ± 2.28 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| Pushing · val · Reverse × 0.50 | cell | 25.00 ± 2.71 | 25.00 ± 2.71 | 0.00 ± 0.00 | 37.11 ± 2.66 | 38.49 ± 2.72 | 1.38 ± 1.22 | 2.05 ± 0.82 | -0.66 ± 0.90 |
| Pushing · val · Quadratic 3.2 | local | 35.55 ± 3.00 | 10.94 ± 1.95 | 0.78 ± 0.55 | 80.21 ± 2.32 | 80.96 ± 2.17 | 0.75 ± 1.02 | 1.49 ± 0.81 | -0.74 ± 0.94 |
| Pushing · val · Quadratic 3.2 | frequency | 50.00 ± 3.13 | 25.00 ± 2.71 | 0.00 ± 0.00 | 45.04 ± 2.95 | 42.89 ± 2.75 | -2.15 ± 2.08 | -0.11 ± 2.13 | -2.03 ± 1.05 |
| Pushing · val · Quadratic 3.2 | cell | 25.00 ± 2.71 | 0.00 ± 0.00 | 0.00 ± 0.00 | 48.36 ± 2.97 | 48.36 ± 2.97 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| Walking · fit · pooled | local | 26.56 ± 7.09 | 0.00 ± 0.00 | 0.00 ± 0.00 | 77.58 ± 4.82 | 77.58 ± 4.82 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| Walking · fit · pooled | frequency | 21.88 ± 6.33 | 3.12 ± 2.17 | 0.00 ± 0.00 | 78.75 ± 5.41 | 77.03 ± 5.33 | -1.72 ± 1.20 | 0.00 ± 0.00 | -1.72 ± 1.20 |
| Walking · fit · pooled | cell | 12.50 ± 3.89 | 0.00 ± 0.00 | 0.00 ± 0.00 | 89.22 ± 3.90 | 89.22 ± 3.90 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| Walking · fit · 65 ms | local | 25.00 ± 7.78 | 0.00 ± 0.00 | 0.00 ± 0.00 | 70.62 ± 6.36 | 70.62 ± 6.36 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| Walking · fit · 65 ms | frequency | 18.75 ± 7.01 | 6.25 ± 4.35 | 0.00 ± 0.00 | 72.81 ± 6.42 | 69.38 ± 6.40 | -3.44 ± 2.39 | 0.00 ± 0.00 | -3.44 ± 2.39 |
| Walking · fit · 65 ms | cell | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 84.38 ± 5.24 | 84.38 ± 5.24 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| Walking · fit · 50 ms | local | 28.12 ± 8.08 | 0.00 ± 0.00 | 0.00 ± 0.00 | 84.53 ± 5.60 | 84.53 ± 5.60 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| Walking · fit · 50 ms | frequency | 25.00 ± 7.78 | 0.00 ± 0.00 | 0.00 ± 0.00 | 84.69 ± 5.65 | 84.69 ± 5.65 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| Walking · fit · 50 ms | cell | 25.00 ± 7.78 | 0.00 ± 0.00 | 0.00 ± 0.00 | 94.06 ± 3.42 | 94.06 ± 3.42 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| Pushing · fit · pooled | local | 31.54 ± 1.59 | 14.16 ± 1.07 | 0.49 ± 0.22 | 72.18 ± 1.61 | 73.04 ± 1.58 | 0.86 ± 0.56 | 1.82 ± 0.49 | -0.95 ± 0.46 |
| Pushing · fit · pooled | frequency | 43.75 ± 1.33 | 18.75 ± 1.33 | 0.00 ± 0.00 | 38.64 ± 1.83 | 37.05 ± 1.64 | -1.59 ± 0.93 | -0.31 ± 0.86 | -1.28 ± 0.41 |
| Pushing · fit · pooled | cell | 37.50 ± 1.83 | 12.50 ± 0.96 | 0.00 ± 0.00 | 40.35 ± 1.80 | 40.97 ± 1.63 | 0.62 ± 0.77 | 0.71 ± 0.80 | -0.09 ± 0.46 |
| Pushing · fit · Reverse × 0.65 | local | 33.59 ± 2.09 | 18.75 ± 1.73 | 0.78 ± 0.39 | 65.66 ± 1.76 | 67.89 ± 1.78 | 2.23 ± 0.77 | 3.26 ± 0.70 | -1.04 ± 0.46 |
| Pushing · fit · Reverse × 0.65 | frequency | 25.00 ± 1.92 | 12.50 ± 1.46 | 0.00 ± 0.00 | 33.16 ± 1.78 | 32.10 ± 1.77 | -1.06 ± 0.76 | 0.15 ± 0.40 | -1.21 ± 0.53 |
| Pushing · fit · Reverse × 0.65 | cell | 25.00 ± 1.92 | 0.00 ± 0.00 | 0.00 ± 0.00 | 35.86 ± 1.68 | 35.86 ± 1.68 | 0.00 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 |
| Pushing · fit · Quadratic 2.4 | local | 29.49 ± 2.02 | 9.57 ± 1.30 | 0.20 ± 0.20 | 78.69 ± 1.73 | 78.19 ± 1.69 | -0.50 ± 0.75 | 0.37 ± 0.66 | -0.87 ± 0.75 |
| Pushing · fit · Quadratic 2.4 | frequency | 62.50 ± 2.14 | 25.00 ± 1.92 | 0.00 ± 0.00 | 44.12 ± 2.17 | 41.99 ± 1.96 | -2.13 ± 1.65 | -0.78 ± 1.64 | -1.35 ± 0.62 |
| Pushing · fit · Quadratic 2.4 | cell | 50.00 ± 2.21 | 25.00 ± 1.92 | 0.00 ± 0.00 | 44.84 ± 2.15 | 46.09 ± 1.98 | 1.25 ± 1.55 | 1.42 ± 1.61 | -0.18 ± 0.92 |

Local uses four nearest histories. Frequency pools by public family and first command. Both use disjoint starts for fitting. Cell optimizes on the evaluated sample within those same public cells. It is an empirical reference. Sensor masks the reading after the same chosen movement. Motion changes the movement while the reading remains masked. Their sum equals Access before rounding. Errors condition on fitted rules and shared training data. They do not capture training variability.
