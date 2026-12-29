# What does one bit reveal before correction?

29 December 2026 · Cycle 22 engineering review · [Action and observation contract](../active_test/DESIGN.md) · [Results by speed](bits.csv)

The free bit at 40 ms is close to uninformative. The later bit can reveal the spring at higher speeds. At 0.50 m/s the mean probability of misidentification drops from 48.60% to 9.18% when comparing the individual bits. This says how well each observation distinguishes two known candidate worlds. It does not measure success at a goal.

| Single bit | Distinct noiseless means | Maximum gap (mm) | Mean identification error | Best error |
| --- | ---: | ---: | ---: | ---: |
| 40 ms, free | 45/90 | 0.360 | 49.16% | 45.23% |
| 100 ms, paid | 55/90 | 7.853 | 29.80% | 0.44% |

Pair the two worlds in [archived motions](../active_test/results/motions.csv) at 200 N/m. Count the five links, three masses and six launches equally, once per physical setting. The two goals share the same signal. For absolute displacement gap g, Gaussian noise of 1.5 mm standard deviation and equal priors, the optimal midpoint bit has error Φ(−g / 3 mm). This assumes the two mean displacements are known. With zero launch or 0.15 m/s both bits are at chance. The 100 ms measurement precedes correction with zero assumed sensor and actuation latency.

The [nominal decision](../active_test/README.md) remains closed. Waiting and then correcting already reaches the perfect-information bound in every one of the 30 contexts. A more informative bit cannot improve on that upper bound. The [prediction study](https://github.com/CLMNTGQ/Physical-JEPA/blob/main/measurement22/README.md) has different histories, observation noise and actions. Its future measurements cannot be supplied to this controller.

## Independent comparison

At 1 kg, 200 N/m and 0.16 s, 50 trajectories overlap the two native MuJoCo guide tables. Maximum differences at 40, 100 and 200 ms were below 0.000010, 0.000017 and 0.000029 mm respectively. The 200 ms column checks zero correction only. No outcomes, auxiliary labels or privileged simulator state enter the bit calculation. This comparison checks the uncorrected dynamics, without calibrating a physical sensor.

Run from this directory with Python 3.12. To include the optional offline comparison, pass the sibling [Démiurge](https://github.com/CLMNTGQ/Demiurge/tree/7373b1a21c16ffaa6bfd25cf473d637eca73ec1a) checkout.

```bash
sha256sum -c SHA256SUMS
python -m unittest -v
work=$(mktemp -d)
python bits.py "$work/bits.csv" --native ../../Demiurge
cmp bits.csv "$work/bits.csv"
```
