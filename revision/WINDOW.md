# Can a shared task tolerance make exploration informative?

**14 December 2026 · Phase 3 · exploratory simulation.** Stop before neural fitting. Both tasks fail the planned feasibility checks at the original goals. Even a perfect reading cannot reach the walking switch criterion at any common tolerance in this archive. The conclusion applies to the specified paired planner and fixed action menus.

[Design recorded before the sweep](https://github.com/CLMNTGQ/probe-or-step/blob/d91d5f31c11b329c960aa61432b902c5b0f9f0b9/revision/WINDOW_DESIGN.md) · [Generated tables](WINDOW_TABLES.md) · [Closest methods and claims](WINDOW_PRIOR.md) · [Next design for review](WINDOW_NEXT.md) · [Scorecard](SCORECARD.md)

## What changes a decision?

For each reset or object there are two pairs of possible worlds. The paired planner knows the two alternatives and the attainable outcomes of every command, with the active member hidden. It can go directly or buy one of two signed movements at a fee of 0.05. A switch occurs when the planner would go directly without a reading and buys a movement when promised its reading. Both choices are made before moving. A perfect reading reveals the member only after payment. A successful movement alone is insufficient to identify exploration.

![Permission-induced purchases by position tolerance on the exposed validation starts](window.png)

### Two constraints on the experiment

- **Can a measurement ever justify the movement?** Even with a perfect measurement, 46 of 64 walking pairs have an empty purchase interval. In 17 a shared direct continuation already works by the time a probe could help both worlds. In 23 a paid motion already works blind by then. In the remaining six a paid motion can help before any direct plan succeeds, and by the time direct becomes competitive a common plan already exists. This partition is a post hoc explanation. The available bit eliminates a further 11 of the 18 nonempty intervals.
- **Can the same requirement work across starts?** At most four of those 18 perfect intervals overlap. With the actual bit only two of seven overlap. Improving the sensor cannot bring the 64 walking pairs to the seven switches required for 10%. Pushing has more overlap, but 114 of the 116 nonempty bit intervals involve reduced reverse actuation. The quadratic-drag family contributes just two. Both families retain equal weight.

The [interval formula](RECOVERY_WINDOW.md) also gives a sensitivity result. For perfect readings every optional motion satisfies the channel condition for every common fee strictly between zero and one half. Its interval is then independent of that fee. The imperfect-channel interval is always contained in it. Consequently 4/64 also bounds the walking switch fraction for any such fee and any distribution over shared tolerances independent of the paired start. This is a finite archive statement. Different targets, commands, response laws, hidden context or outcome distributions require a new calculation.

## Decisions at the original development settings

| Validation evidence | Walking | Pushing |
|---|---:|---:|
| Starts and paired contexts | 32 and 64 | 256 and 512 |
| Original tolerance | 1 cm | 4.5 cm |
| Switches with the available bit | 1/64 | 37/512 |
| Switches with perfect readings | 3/64 | 41/512 |
| Already purchased blind | 21/64 | 11/512 |
| Refuse even with access | 42/64 | 464/512 |
| Paired planner's net gain from access | +0.70 pt | +3.04 pt |
| Largest switch count across shared tolerances, bit | 2/64 | 55/512 |
| Largest switch count across shared tolerances, perfect | 4/64 | 61/512 |

The maxima are descriptive, attained separately. Neither substitutes for the original operating point. On fitting starts the largest bit counts are 3/64 and 100/1,024. Sweeping a threshold creates no independent starts. See the [generated tables](WINDOW_TABLES.md) for all families, uncertainties, nulls and failures.

### Direct motion and the hidden state

The single training-selected continuation succeeds on 55.47% and 30.86% of validation cases, within the intended 20–80% range. Pre-probe member decoding on balanced pairs is exactly 50% by construction. The two hidden members have disjoint sets of training-optimal direct plans in both walking families and only one pushing family.

At matched direct motion the predeclared rule selects a continuation on fitting data separately for each family and member. Against using family alone it transfers at **−5.47 ± 4.59** and **+1.66 ± 1.00** raw success points, respectively. Neither gain reaches ten points. This measures a transferred rule. A negative result can occur when the mapping from a known member to a suitable plan fails to transfer.

A second, retrospective calculation reoptimizes the direct plans on the same evaluation starts. With only family information before revealing the member, the incremental optima are **+2.34** and **+0.59** points. When the planner already knows the paired context they are **+0.78** and **+4.00** points. Each matched optimum is nondecreasing because the informed rule can always ignore the state. Neither calculation supplies an out-of-sample estimate.

### What changes when the robot sees only public history?

Within each public family and first-command cell, average joint reading and success probabilities over the unknown member and start before optimizing. This exact empirical reference switches on 12.5% of both validation banks. It knows the empirical evaluation distribution. A measurement can resolve reset uncertainty as well as member uncertainty, so the perfect paired switch fraction does not bound a public rule.

With four nearest training histories from the same first command, the public rule switches on **1.56%** and **15.04%** of validation pairs. Its net effect of allowing access is **−0.08 ± 1.13** and **+0.69 ± 0.77** points. On pushing, using the reading on the selected movement adds 1.14 points and changing the motion while masking that reading costs 0.46 points before rounding. Switching frequently can coexist with little gain. The frequency control has no switches and zero access gain in walking. In pushing it switches on 12.50% of pairs and loses 1.07 ± 1.04 points. The four-neighbor check supplements the [earlier eight-neighbor analysis](FORK.md).

All ± values denote one descriptive standard error of paired start means. Average the two families within each start first. These errors condition on the fitting data and omit variability across training banks. The small walking sample and reused development outcomes preclude a general performance claim.

## Audit and replay

1. [Reconstruction](window_data.py) uses the recorded walking errors with upright and heading guards. The pushing equations reuse the original mass, friction and noise streams. Bit laws, all 69,120 original validation success indicators and all 576 signed decision pairs agree with the stored results. Training masks are reconstructed. No new robot trajectories, reserved seeds or trained networks were used.
2. [Sweep](window_analysis.py) compares min–max endpoints with direct expected success optimization over suffixes, both readings and hidden worlds at each local threshold, between thresholds and beyond the last event. An early working table used validation names for fit families. The corrected report uses the actual fit labels. Estimates and decisions were unchanged.
3. [Second implementation](window_audit.py) encodes which of the two states each suffix serves, then reconstructs the pooled switch curves at 149,741 distinct task/split/radius entries including zero. It checks both channels, the original decisions and the frequency scores. It shares the reconstructed physics. This is a computational cross-check by the same operator.
4. [Report generator](window_report.py) writes the [tables](WINDOW_TABLES.md) and [figure](window.png). [Per-pair bounds](window_bounds.csv) include empty intervals, radii in metres and the two channel distances. [Curves](window_curves.csv.gz) store zero and every radius where a reported quantity changes for a start, including cancelling events. Use the last row with radius at or below the requested value within each task, split and family. Rates and utilities are fractions. [Summary](window.json) and [audit](window_audit.json) retain unrounded values.

From the repository root in a Linux checkout with Python 3.12 and GNU core utilities, run

```bash
python3.12 -m venv .venv-window
source .venv-window/bin/activate
python -m pip install -r revision/window_requirements.txt
bash revision/window_verify.sh
```

[Verification](window_verify.sh) checks [input hashes](window_inputs.sha256), regenerates the outputs in a temporary directory and compares all six files byte for byte. Tested on Linux x86-64, Python 3.12.16 and AMD EPYC 9V74, one OpenBLAS thread. The two checks took 6.60 and 6.50 seconds excluding setup, one with only the required files copied into a separate directory. Both used the same new virtual environment. Different numerical libraries, compression or font rendering can affect byte comparisons. This verifies the archived analysis only. An independent clean-clone reproduction, simulator build and full paper rebuild remain open.

## Decision for the paper

The proposed learned-planning experiment fails the two-task screen. No further fitting or selection of a favorable radius on these banks. The earlier [A1 question](A1.md) concerns measurement access after fixed motion and remains the draft primary. The archive establishes neither a neural advantage nor a general impossibility. See the [claim ledger and literature limits](WINDOW_PRIOR.md). No change to the manuscript, protocol, test allocation or review ratings.
