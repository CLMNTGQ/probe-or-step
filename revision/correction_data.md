# Replaying the correction comparison

[1B findings](correction_window.md) · [Prospective design](correction_design.md) · [Input and output digests](correction_manifest.json) · [Original calibration](CALIBRATION.md)

Run from the repository root with Python 3.12.16 on Linux. Use a fresh output directory for each replay. Assertions check the numerical invariants. The compact replay uses the stored MuJoCo measurements and does not import the policy.

```bash
python -m pip install -r revision/window_requirements.txt
bash revision/calibration_verify.sh /tmp/calibration-replay
python revision/test_correction.py
bash revision/correction_verify.sh /tmp/correction-replay
```

The [first scorer](correction_score.py) validates 31,104 original branches, both grid resolutions and the original decision table. The [second scorer](correction_check.py) reconstructs the joint masks from failure bits and directly enumerates the best continuation using only the two masks and the observation probabilities. It checks movement choices, values, denominators, the public access decomposition and the grouped estimates. Its input has no fitted policy. The [unit tests](test_correction.py) use abstract choices to cover exact cost ties, uninformative signals, informative signals, shared plans, a dominant wait, threshold inclusivity and mask order.

## Regenerating the raw walking data

Use the [pinned robot, BAM and walking policy](../research/microduck-sim/README.md#robot-pairing-and-task) with absolute paths in RL, BAM and WALK. The [manifest](correction_manifest.json) records source revisions and SHA-256 values. The checks below compare the compact files, validation scores and geometry chart. To resume an interrupted batch, reuse only a directory from the identical protocol and software environment.

```bash
python -m pip install -r revision/calibration_requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONPATH="$PWD/experiments:$PWD/revision:$BAM:${PYTHONPATH:-}"
export MUJOCO_GL=egl LP_NUM_THREADS=1
root=$(mktemp -d)
python revision/correction_walk.py "$root/rows" --jobs 4
python revision/correction_score.py --rows "$root/rows" --out "$root/packed"
python revision/correction_check.py "$root/packed"
for f in "$root"/packed/correction*; do cmp "$f" "revision/$(basename "$f")" || exit 1; done
python revision/correction_cases.py --out "$root"
cmp revision/correction_cases.csv "$root/correction_cases.csv"
python revision/correction_example.py --bank "$root/packed/correction_bank32.npz" --out "$root/example.jpg"
```

The [post hoc case replay](correction_cases.py) reads the committed bank, selects the first valid coarse plan for each gain in the two disjoint negative-pulse cases, and checks both plans under both gains without intermediate restoration. All eight outcomes are already in the full denominator. The [illustration script](correction_example.py) reruns the first validation reset and checks four branch outcomes against the compact bank before rendering. EGL pixels may differ across platforms. The renderer evaluates a copy of the final integrated state. Walking errors use MuJoCo's last evaluated kinematics, up to 5 ms earlier. MicroDuck meshes © Pollen Robotics, unmodified. The [rendered plate](correction_example.jpg) is shared under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The plots and annotations are project additions.

## File conventions

- The four `correction_bank*.npz` files each cover 16 consecutive starts. Offsets 00 and 16 are fit, offsets 32 and 48 are validation. The seed is 2026122400 plus the global start index. Each file stores the seed, number of uninterrupted replays, SHA-256 of terminal poses (little-endian float64 in C order), full precision error array and segment counters. Raw terminal poses remain reproducible from the simulator. The original [signal archive](calibration.npz) holds the verified histories and paid pulses.
- Error axes are start, gain (0.6, 1.4), movement (direct, wait, positive, negative), first command, second command, duration (1200, 1300 ms) and statistic. Statistics are maximum planar miss in m, maximum absolute wrapped yaw error in rad over the last ten samples, and minimum upright alignment over the complete movement including the approach. The source [command order](calibration_walk.py) is unchanged.
- Telemetry has the same first seven axes followed by phase and counter. Phases are movement, first correction, second correction and hold. Counters are planned ticks, observed elapsed ms, physics substeps, motor-substeps at the PWM bound and motor-substeps exceeding the symmetric MuJoCo torque limit. The two saturation counters can overlap. [Phase totals](correction_timing.csv) count 15 simulated motors per step and weight each complete branch once, including shared prefixes. The four-command grid is a subset of the nine-command grid.
- [Masks](correction_masks.csv) use hexadecimal integers. Bit zero is the least significant bit. For walking, bit $u k + v$ is the ordered pair of command indices $u,v$ at grid width $k$. A success bit requires all three constraints. Individual failure masks can overlap. [Geometry](correction_geometry.csv) distinguishes zero successful plans from failure of every plan on a single constraint. A low-empty row has solutions only at high gain. The both-empty and shared categories are separate.
- Pushing masks follow the upper-triangular pair order from [the analytic transfer control](calibration.py), with 28 or 91 unordered pairs. Its motion starts and finishes at rest. The wait duplicates direct and there is a single rest endpoint. Separate walking failure masks have no meaning here. No pushing trajectory is reported as a simulated MicroDuck walk.
- [Decisions](correction_rows.csv) use split-local, zero-based indices. In walking, validation row zero means reset 2026122432. The original menu excludes wait. The wait menu includes all four movements. Columns without a prefix use privileged paired outcomes. Columns starting with `local_` use four nearest fitting histories with the same approach command. The first move and continuation lookup have no access to the actual hidden gain. Measurement probabilities are integrated exactly.
- [Summary](correction_summary.csv) reports integer counts for binary indicators, means and start-level standard errors for continuous outcomes. The signal value at fixed selected motion plus the change in masked motion equals access gain. [Paired changes](correction_changes.csv) subtract 1200 ms from 1300 ms on the same starts with wait available. Increases and decreases use a numerical tolerance of $10^{-12}$. Multiple arms, grids and windows are dependent comparisons.
