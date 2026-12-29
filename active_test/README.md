# Does paying for a reading require moving differently?

29 December 2026 · [Design](DESIGN.md) · [Decision record](../AIDR/0030-retain-free-launch-ties.md)

**Stop this exploration claim.** In all 30 nominal contexts, waiting and correcting at 100 ms matches the best possible result with perfect knowledge at correction. The hidden variable is the presence of a spring engaging above 10 mm. The observations are noisy bits at 40 and 100 ms. The second costs five percentage points of success probability at the primary setting.

| Comparison at equal prior | Result |
| --- | ---: |
| Spring activated before correction | 110/180 fixed launch cases |
| Extra bit improves expected success at fixed launch before fees | 56/180 |
| Best blind plan already succeeds in both worlds | 26/30 contexts |
| Best blind plan and perfect information both achieve only 50% | 4/30 |
| Buying beats the best free launch after the fee | 0/30 |
| A purchase requires leaving every optimal free launch | 0/30 |

The four remaining contexts all have a 0.55 kg mass, a positive goal and a link. Even perfect identification at correction leaves one world unreachable under the available actions. Since a free plan attains the upper bound in every context, buying costs exactly five points relative to the optimum. The 180 launch cases repeat the same 30 contexts six times.

In the [earlier stiffness test](results/history.csv), 10/24 contexts still justify payment. All ten admit an optimal free launch that is also optimal with the extra reading. Relaxation yields 0/24 purchases. This distinguishes valuable sensing from a need to perform a different movement.

## Robustness and boundaries

- [Price grid](results/prices.csv) and [summary](results/summary.csv) cover 720 combinations of context, launch cap, prior and fee. No strict purchases or necessary changes, including at zero fee where ties go to the free option.
- [Stress tests](results/stress.csv) freeze the nominal rule and vary stiffness and prior over nine combinations per context. No purchase reversal in 270 evaluations. Mean regret against a reoptimized policy was 5 points, with a maximum of 100. The action and correction can be brittle even when the buy decision is stable.
- [Numerical checks](results/checks.csv) cover 13,500 branches. Half-step refinement changes no success label or primary decision. The independent-bit null improves by less than 10⁻⁹ points. Inspect [motions](results/motions.csv) and [launch-specific policies](results/launches.csv) for the full enumeration.

Known laws, no movement cost and a single correction limit the conclusion. Use an externally justified action budget and verify that information can change reachable success before the next learned experiment. The uncorrected Physical-JEPA forecasts do not implement these branches. Robot transfer and A1 stay separate.

## Reproduce

From this directory with Python 3.12.16 and NumPy 2.3.5, run

```bash
sha256sum -c SHA256SUMS
python -m unittest -v
work=$(mktemp -d)
python decision.py "$work"
diff -r results "$work"
```
