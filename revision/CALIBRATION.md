# Does an exploratory command pay under a hidden change in response?

**16 December 2026 · Phase 3 · exploratory simulation.** The two-task screen failed. The pushing study contains a useful decision with a simple history-based policy. The walking study exposes a control constraint even with a perfect observation. Keep A1 as the draft primary. No neural fitting or confirmation follows from this pilot.

[Plan](WINDOW_NEXT.md) · [Design committed before collection](https://github.com/CLMNTGQ/probe-or-step/commit/2ffbac9c3f9a4e075eab2ed2e081fd676f23a8d5) · [Generated results and failed checks](CALIBRATION_TABLES.md) · [Prior study](WINDOW.md)

![Calibration decisions](calibration.png)

## Why the two tasks differ

**Walking.** Among 32 validation resets, on the four-command grid there are 28 for which neither probe direction allows success in both gain states, even if the continuation can differ by state. On the other four a single continuation already works in both states after the negative probe. On the nine-command grid the corresponding counts are 26 and six. No direction ever yields two nonempty, disjoint sets of successful continuations. This explains the zero paired switches even with perfect information. The public controller still has reset uncertainty. Its access gains are 0.63 and 0.94 points, both below the planned one point.

[Post hoc geometry check](calibration_geometry.py) with `python revision/calibration_geometry.py revision` separates position and heading. Allowing the sign to vary per start, the low-gain member admits a plan on 15 of 32 starts on the base grid, versus 32 for high gain. In the low-gain state 30 satisfy position and upright alone and 19 satisfy heading and upright alone. Only their conjunction defines success. Adding midpoints gives 16 feasible low-gain starts. The experiment identifies a limitation of these motion choices, targets and times. It gives no population bound.

**Pushing.** The paired decision changes on 88/256 objects or 91/256 on the finer grid. The four-neighbor rule gains 8.05 ± 1.73 and 10.25 ± 1.74 net points from access, respectively. Using the reading after the same selected motion accounts for 9.22 and 12.05 points. Changing motion with the reading masked costs 1.17 and 1.80 points. The benefit in this comparison depends on using the reading. The prescribed fixed-plan state comparison fails on both grids, even after reoptimizing on validation.

**Why retain that failure?** A plan selected by gain alone ignores the object's history. In a separate post hoc check with the same four neighbors, giving the direct controller the true gain improves success by 13.28 and 13.87 points. This changes the estimand. It cannot replace the original gate on exposed data. A second check forces positive or negative probing with the same reader. The adaptive rule beats the stronger fixed sign on pushing by 4.34 ± 1.49 and 2.32 ± 1.23 net points. Those smaller contrasts quantify what remains once a fixed probe can already adapt its continuation.

**Recommendation for review.** Retain the failed pilot and distinguish whether a reading helps a correction from whether its anticipation justifies moving. If the movement question continues, first design a test of remaining correction time at fixed observation quality and original goals. Keep the existing horizon as a control. Report the two direct state comparisons side by side, with any revised criterion justified before fresh data. Test against a fixed signed probe with the same reader. The present study cannot establish an advantage for a world model or JEPA.

## What was measured

One start is a MuJoCo reset or an object with its own mass and friction. Two ordinary commands precede a hidden, equiprobable gain change. Both possible worlds share the same history, so decoding the future sign before probing is at chance by construction. The gain multiplies commanded yaw rate in walking (0.6 or 1.4) or signed force in pushing (1 ± 0.045/0.13). This simulates a change in the command response. The gain magnitudes are benchmark choices derived from the existing tolerance scales. No hardware distribution was measured.

The paired planner knows the two alternatives and every suffix outcome. The public controller sees the first command and the recorded history. It takes the four nearest standardized fitting histories with that command. Both can continue directly or pay 0.05 for a positive or negative probe. Fit the one-bit reader on 32 walking starts or 512 objects. Integrate both gain states and response probabilities for 32 disjoint walking starts and 256 disjoint objects. Reuse starts across the original and midpoint grids. Pushing integrates sensor noise analytically. Walking uses recorded sensor responses. Every start, including failures, enters each comparison.

Three contrasts must stay distinct.

- **Switch rate** counts paired starts where permission to use a future reading changes the planner's decision from direct to probe.
- **Net access gain** compares the public policy with and without permission, including the movement fee. Masking after the same chosen movement separates the contribution of the reading from changing the physical action.
- **State gain at direct motion** compares a single fixed continuation with a table indexed by the true gain. The screen requires ten points both for plans transferred from fitting and for an optimistic reoptimization on validation. The extra history-conditioned comparison uses a different class of plans and remains exploratory.

## Reproduction and limits

[Simulator](calibration_walk.py) · [Evaluation](calibration.py) · [Second scoring implementation](calibration_check.py) · [Report generator](calibration_report.py) · [Per-start decisions](calibration_rows.csv) · [Unrounded estimates](calibration.json) · [Additional contrasts](calibration_check.json)

Run from the repository root with Python 3.12.16 on Linux. For archive verification the smaller [numerical environment](window_requirements.txt) suffices. For simulation use [the full environment](calibration_requirements.txt) and the [pinned RL, BAM and walking policy](../research/microduck-sim/README.md#robot-pairing-and-task). Supply new output directories.

```bash
python -m pip install -r revision/window_requirements.txt
bash revision/calibration_verify.sh /tmp/calibration-replay
# Full recollection after exporting RL, BAM and WALK
python -m pip install -r revision/calibration_requirements.txt
WORKERS=8 bash revision/calibration_verify.sh /tmp/calibration-simulation --simulate
```

The compact archive stores seeds, histories, sensor traces, success masks and four blocks of unrounded walking errors. Recollection saves pose traces per start. The direct branch carries five padding samples at the front for equal array lengths. Discard these for time-series analysis. All 31,104 walking continuations and 419,328 pushing outcomes on the fine grids include the base-grid actions. They share starts and are dependent. Input command bounds were checked. Motor saturation was not separately logged, which limits mechanism attribution.

The checks compare shared prefixes, regenerate every walking success mask, verify the perfect-reading ceiling and test identical response laws and outcomes for duplicated members. Uninterrupted replay checks 48 trajectories across the four split boundaries. A separate summation verifies the public net and access estimates. All checks use the same operator. Bytewise output checks can depend on numerical and graphics libraries. No independent reproduction, hardware validation, confirmatory inference or neural comparison is implied.
