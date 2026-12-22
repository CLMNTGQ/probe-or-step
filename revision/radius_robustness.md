# Do the same corrections work after a new start?

## Verified progress

**22 December 2026 · Study 02 · Exposed two-tile simulation.** The [previous audit](decision_boundary.md) found 88 opportunities for perfect floor identity after the arc in 46,080 dependent draw-by-radius comparisons. Four rows had an opportunity on both reset draws. In **two of these four**, a single correction for each floor succeeds on both draws. All four occur at the 10 mm radius, with the goal at (180, −70) mm. None survives a requirement to work throughout the 9.5–10.5 mm band.

[Design written before this computation](radius_design.md) · [Four original radii](../sweep/geometry/radii.csv) · [Continuous intervals](../sweep/geometry/intervals.csv) · [All four repeated cases](../sweep/geometry/repeats.csv)

## Failures and limitations

The forward movement has one opportunity on a single draw and none repeated at the original radii. Across both movements, neither repeated disjointness nor a stable correction pair survives symmetric perturbations of 0.5, 1 or 5 mm at any original radius. A narrower interval can work. A failure at ±0.5 mm means at least one radius in that band fails, even when other radii succeed.

We varied the public success radius analytically, holding endpoints, gait, goal and alignment fixed. This is a geometric sensitivity analysis. It provides no estimate of sensor noise, numerical drift, physical reliability or success on future starts. The evaluator knows every suffix outcome. Two resets cannot establish population stability. The 32 families were already exposed, and the earlier four-radius counts were known before this follow-up. No fitting, simulation, new test allocation, training or hardware experiment took place. [A1](A1.md), the original comparisons and the scorecard are unchanged. Démiurge outcomes remain excluded from scoring.

## Same radius, same two worlds, two reset draws

A row fixes a family, payload, tile pair and goal. Each prefix therefore has 32 × 3 × 12 × 5 = 5,760 rows. Crossing them with four radii gives 23,040 row–radius comparisons and 46,080 after counting the two draws separately. The independent unit is the family. We retain all failures and the identical-floor control.

A draw offers an opportunity if each world has a successful correction among the eight and the worlds have no successful command in common. A **repeat** requires that event on both draws at the same radius. A **persistent pair** additionally requires a successful correction for each world that can stay fixed across draws. This stricter check helps distinguish a response to floor identity from a response that also depends on the reset.

| Historical prefix | Radius in mm | Single-draw events | Rows on either draw | Repeats | Persistent pairs | Repeats across ±0.5 mm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Forward | 10 | 0 | 0 | 0 | 0 | 0 |
| Forward | 25 | 0 | 0 | 0 | 0 | 0 |
| Forward | 50 | 0 | 0 | 0 | 0 | 0 |
| Forward | 100 | 1 | 1 | 0 | 0 | 0 |
| Arc | 10 | 82 | 78 | 4 | 2 | 0 |
| Arc | 25 | 3 | 3 | 0 | 0 | 0 |
| Arc | 50 | 0 | 0 | 0 | 0 | 0 |
| Arc | 100 | 3 | 3 | 0 | 0 | 0 |

Only three families account for the four repeated rows. The two persistent pairs have less than half a millimetre of clearance at the chosen threshold.

| Family | Load in g | Tile | Repeat interval in mm | Commands shared across draws on A | Commands shared across draws on B | Repeat clearance in mm |
| --- | ---: | ---: | --- | --- | --- | ---: |
| 328 | 67.5 | 2 | [9.5542, 12.5505) | 0, 7 | 6 | 0.4458 |
| 331 | 120 | 11 | [9.8446, 10.3319) | 7 | 2, 4 | 0.1554 |
| 344 | 120 | 7 | [9.7239, 10.0670) | None | None | 0.0670 |
| 344 | 120 | 8 | [9.9154, 10.0670) | None | None | 0.0670 |

For example, the same floor-specific choices in family 328 still work at 10.5 mm, but at 9.5 mm at least one world on one draw cannot reach the goal. The interval boundaries above are rounded only for display. Tests use the full numerical values computed from archived coordinates.

## Could any shared radius change this diagnosis?

For each draw, world and correction, let the error be terminal Euclidean distance in millimetres, or infinity if minimum vertical alignment was below 0.5. Let $d$ index the two draws, $w$ the two worlds and $b$ the eight corrections. Extending the [fixed-motion interval calculation](RECOVERY_WINDOW.md) to two draws gives

$$
L=\max_{d,w}\min_b e_{dwb},\qquad
C=\max_w\min_b\max_d e_{dwb},\qquad
H=\min_{d,b}\max_w e_{dwb}.
$$

The repeat interval is $[L,H)$. Each world must have at least one winning command in each draw. Requiring that command to stay the same across draws raises the lower bound to $C$. Both intervals end when any correction succeeds in both worlds on either draw. At that endpoint disjointness fails. A closed perturbation band of width $2\epsilon$ around $r$ must satisfy $r-\epsilon\ge L$ or the corresponding condition for $C$, and $r+\epsilon < H$.

| Prefix | Criterion | Any finite radius | Some radius in [10, 100] mm | Some original radius | Maximum at one common radius |
| --- | --- | ---: | ---: | ---: | ---: |
| Forward | Repeat | 8 | 8 | 0 | 2 |
| Forward | Persistent pair | 8 | 8 | 0 | 2 |
| Arc | Repeat | 39 | 30 | 4 | 12 |
| Arc | Persistent pair | 28 | 23 | 2 | 10 |

Each column counts rows out of 5,760. The first three allow a different radius in each row. The last column maximizes overlap at a single radius across all rows by counting lower endpoints and removing intervals ending at or before each start. The maxima are descriptive, with no change to the original operating points. Distinct rows can require different suffixes even when they share a radius. All five goals appear separately in the linked tables.

**Decision.** Preserve the negative historical benchmark. These results offer little support for solving the problem by changing the tolerance alone. After simulator acceptance, test the same two-draw correction criterion on the proposed direct, pivot and wait movements before fitting any selector. A proof that floor identity changes a useful correction still leaves open whether the robot can infer that identity and whether the movement repays its fee.

## Reproduce

From the repository root with Python 3.12.16 and NumPy 2.3.5, run

```bash
bash sweep/verify_radius.sh
```

This replays the prior archive and decision checks, runs [seven additional controls](../sweep/test_radius.py) and compares all three new tables byte for byte. The [implementation](../sweep/radius.py) checks direct success sets at zero, every finite error breakpoint and each original perturbation band. Tests include 256 binary patterns for a two-command menu, an infeasible world, identical worlds, touching intervals and changing successful commands. The [historical manifest](../sweep/SHA256SUMS) pins the raw data. Only families 320–351 enter the new geometry calculation.
