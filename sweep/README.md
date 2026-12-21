# Study 02 · Calibrating the value of an exploratory action

[Paper](../paper/main.pdf) · [Decisions by context](results/contexts.csv) · [Price summary](results/summary.csv) · [Reliability](results/reliability.csv) · [Historical studies](../paper/appendix.md)

**At the reference price of 0.05**, predicted net gain is −7.19 points and observed gain is −7.61. Mean absolute error is 1.78 points across 720 contexts. A positive estimate selects the arc in 108 contexts. All those choices can be reproduced by keeping only goal and tolerance in the first decision. This last comparison is a [post hoc check](results/coarsening.csv). Both rules retain the original continuations. Neither is evidence for a learned world model.

### Reproduce

Run `bash sweep/verify.sh` from the repository root with Python 3.12 and NumPy 2.3.5. The script checks hashes, refits the two packet decoders and continuation rules on the 16 designated fitting families, verifies all 180 rational cases and compares the decision arrays and tables against their archived values. No additional repository, model or simulator is needed for replay.

To regenerate the outcomes in a new directory, install the pinned dependencies and run

```bash
python -m pip install -r sweep/requirements.txt
bash sweep/regenerate.sh .probe-sweep-cache/simulation
```

The script verifies upstream asset digests. Use the same CPU build for byte comparison. `JOBS` controls integration workers. Both prefixes use velstand feedback. Masking withholds only the information for the suffix choice.

### Interpreting the tables

[The evaluator](decision.py) uses a separate fit for each payload and material pair. The first 60 ticks fix the motion, then a suffix runs for 20 ticks. Command 6 is the specified forward motion, command 2 the candidate probe. Each decoder uses the last three 20-channel samples of a prefix. It thresholds the standardized nearest-centroid distance difference. Each per-bit suffix maximizes empirical joint mass of that bit and success. Ties use the lowest index. The comparison to a fixed action uses all eight uninterrupted commands fitted on the same starts for the known goal and radius.

`predicted_gross` and `observed_gross` precede price. The forecast comes from the same starts used to fit the lookup, so optimism is possible. Subtract the fee once from either value to obtain net gain. No realized bit is available at the first choice. Regret compares the chosen arm with the larger of the two validation means in each context. This plug-in maximum is optimistic. Reliability intervals are left closed and right open. The empty positive bins matter. No group between zero and +10 points tests calibration at the positive decision boundary for the 0.05 fee.

`I_probe` and `I_direct` compare usable and masked packets with each prefix fixed. `I_excess` subtracts the latter from the former. It can be positive if direct feedback hurts. It does not by itself establish information value. `perfect_*` uses true tile identity with fitting-bank choices. `paired_ceiling_*` uses the actual outcomes and is inaccessible to the controller. [Exact calculation](results/exact.csv) and [coarsened selector](audit.py) address different questions.

## Shared benchmark

[Development design before integration](DESIGN.md) · [Study 01 record](https://github.com/CLMNTGQ/Physical-JEPA/commit/42fd9a2210afa16ed8e9875682e2a9c83582ae22) · [Study 02 record](https://github.com/CLMNTGQ/probe-or-step/commit/c84a85ab2effe4be432a15f3c1e5901ae7c41bec) · [References](REFERENCES.md)

Both checkouts contain byte-identical copies of `common.py`, `integrate.py`, `physical.py`, `joint.py` and six outcome banks. The simulator comes from [Physical-JEPA](https://github.com/CLMNTGQ/Physical-JEPA/blob/42fd9a2210afa16ed8e9875682e2a9c83582ae22/experiments/microduck/simulator.py) at SHA-256 `046f45ac001df18297c7e311eca29f90e16ab0e9b961ff3c4e151f45d6a39338`. Probe-or-Step vendors that file and the asset fetcher locally. No checkout imports the other or calls an online service to score results. The only inter-study inputs to the join are the [forecast losses](results/models.csv) from Study 01 and the [decision outcomes](results/frontier.csv) from Study 02. Each repository carries its companion's table as a checked snapshot. No forecasts enter the decision policy.

### What the files contain

- `bank/bank-*.npz` has eight families per file. Ordered IDs 256–271 fit the decision lookup and 320–351 evaluate both studies. All were previously exposed. Each family shares voltage and distance to the seam. Axes start with family, load, repeat and far tile. Two repeats independently redraw launch jitter, settling and actuator delay. A and B share the complete start within each repeat. A is index 0, including in the A/A control.
- The next axes of `xy` are command and coordinate in metres. `upright` is minimum vertical alignment, `hit` is first far-tile contact in controller ticks, 81 for no contact. `bit_input` stores 60 proprioceptive values per prefix. `fork_xy` and `fork_up` use axes prefix then suffix. Settings and replay checks are evaluator fields. Bodies, delay queues, motor state and gait state are restored at forks.
- 48 × 3 × 2 × 12 = 3,456 world starts. Eight constant commands and 16 prefix/suffix combinations share two identical branches. This gives 76,032 terminal branches before validation replays. The 288 independent full-command replays agreed at stored precision, including hit time and minimum alignment. A separate integration from Study 02 reproduced every common field of families 256 and 351. The independent sampling unit remains the family.
- [Physical checks](results/physical.csv) report raw and differenced RMS variation between resets divided by √2. For paired changes d₁, d₂, mean(d₁d₂) equals mean((d₁²+d₂²)/2) minus mean((d₁−d₂)²/2). This is a repeatability diagnostic conditional on settings. Its noise interpretation requires independent redraws with equal means. Exact replay tests numerical consistency separately.
- The oracle compares choosing one command for both possible outcomes against choosing separately, with both outcome matrices already known. It holds a start, goal and action set fixed. Distance costs in mm and binary success are separate. A different motion, reset information or a new action set can change the decision beyond this contrast.
- [Joint map](results/joint.csv) and [counts](results/joint_counts.csv) retain all 36 physical settings × four tolerances × four fees. Success requires terminal distance within the radius and alignment ≥0.5. Every comparison averages the original five goals equally. A candidate needs lower mean squared error than zero change, positive net gain, positive excess information contrast and positive advantage after cost over the best fixed command chosen on fitting data. The stronger flag additionally requires a win over ridge. Margins within 1e−10 of zero count as ties.
- Simultaneous one-sided exploratory bounds subtract the 95th percentile of the maximum centered bootstrap deviation across the relevant grid from each point estimate. The same 5,000 whole-family draws use seed 72130001. Scope is per model, action summary and contrast over 36 settings, or per decision metric over 144 settings. Fees translate the latter exactly. These intervals condition on the fitting banks and model seeds. They do not jointly cover all models and metrics or provide confirmation.

**Result.** No joint candidate in 576 cells, even at zero fee. This is a finite-grid failure. There is no identified universal threshold. Individual goal results cannot replace the equal-weight comparisons. See the [complete checksums](SHA256SUMS).
