# Probe-or-Step

**[Read the paper (PDF)](paper/main.pdf) · Study 02 · When Is an Exploratory Step Worth Taking?**<br>
**Question.** Before moving, can a robot predict whether testing the floor will repay its cost?<br>
**Method.** Check net gain Δ, packet value and regret on an exact binary task and paired MicroDuck simulations in MuJoCo.<br>
**Result.** At a five-point cost, predicted gain averaged −7.19 points and observed gain −7.61. The arc beat forward motion in 62 of 144 settings and a fitted fixed command in **none**.<br>
**Limit.** Only 32 evaluation families were reused across the grid. No untouched confirmation or hardware trial was run.

**Simulation limitation.** The [motor audit](sweep/MOTOR-AUDIT.md) found a friction indexing error in the original dynamics. All 16 sampled trajectories changed under the corrected lookup. The scores below describe the historical version only.

## Did the price grid miss a useful reading? · 27 December 2026

**Across the entire 0–10 point range, no query has a common price at which the reading makes an otherwise unprofitable arc win in both family blocks.** Two of 720 queries qualify when pooled. The initial selector declines both at the relevant prices. [The interval check](revision/price_intervals.md) preserves ties, masked and shuffled controls, and an out-of-range exception. Keep the menu and fees unchanged.

## When the reading changes the decision · 27 December 2026

**At a five-point price the reading changes whether the mean arc advantage is positive in 0 of 720 queries.** The [break-even check](revision/break_even.md) holds motion and price fixed. At ten points, one unselected query crosses the threshold in the pooled data. No crossing repeats on both family blocks at any of the four prices. Preserve the free uninterrupted command and freeze this menu.

## Why the first choice matters · 26 December 2026

**The movement explains most of the gain.** A [post hoc policy](revision/switch.md) can choose an uninterrupted command, a forward prefix or a paid arc. At a five-point charge it gains **2.055 points** over the fitted free option. Reading the arc packet contributes **0.067 points** with the initial choices fixed. All 68 selected arcs still win without the reading and target the same location.

**Physical limitation.** The ridge forecast improves arc endpoint error from 9.364 to 7.335 mm but worsens relative displacement error from 3.604 to 4.283 mm. The evidence supports a small correction benefit on the historical bank. The specific action-response hypothesis fails.

[Two-option ceiling](revision/ceiling.md) · [Results and uncertainty](revision/switch.md) · [Reproduce](sweep/verify_switch.sh) · [Decision](AIDR/0025-separate-correction-from-first-choice.md)

## What information would change the correction? · 23 December 2026

**Verified progress.** After the arc, an oracle choosing between two corrections captures **320 of 329** extra successful states available with perfect knowledge of floor and launch. This is a calculation with all outcomes known. The best binary message can group different floors together.

**Failures and limitations.** Even perfect information gains only **0.357 percentage points** on average. Its best setting averaged over the five goals reaches **2.8125 points**, below the five-point fee. A single goal exceeds the fee in 23 of 144 settings. Two corrections fall short in nine rows. No message has been inferred from real sensors on new starts.

**Observed packet test.** On separate exposed families, the [nearest matching start](revision/packet.md) prompted 443 switches after the arc. It rescued 76 failures and spoiled 82 successes. The oracle result has not transferred to this sensor rule.

[Information by source](revision/reveal.md) · [Sensitivity to the radius](revision/radius_robustness.md) · [Executable checks](sweep/verify_reveal.sh) · [Next experiments](nextstep.md)

## Original comparison

| Same reset | Forward after 1.2 s | Exploratory arc after 1.2 s |
| --- | --- | --- |
| ![Initial state in MuJoCo](paper/figures/start.jpg) | ![Forward motion](paper/figures/forward.jpg) | ![Exploratory arc](paper/figures/arc.jpg) |

**Why the distinction matters.** Even on identical tiles an arc can improve the final position. Masking the packet while keeping the movement fixed isolates what the reading adds. At the reference price, a rule using only the goal and tolerance reproduces all 720 first choices.

[Reproduce](sweep/README.md) · [Calibration plot](paper/figures/calibration.pdf) · [Results by price](sweep/results/summary.csv) · [Historical studies and failed pilots](paper/appendix.md)

**[Study 01 · Physical-JEPA](https://github.com/CLMNTGQ/Physical-JEPA)** predicts the effect of a floor change before the first crossing. We share its simulation bank and evaluate the decision independently. [Read the paper (PDF)](https://github.com/CLMNTGQ/Physical-JEPA/blob/main/paper/main.pdf)

**[22 December · Development audit](revision/decision_boundary.md)** — After the arc, successful corrections differ enough to make floor identity valuable in **88 of 46,080** dependent comparisons. Only four of the 84 affected rows repeat across both launches. The prospective interface excludes measurements after tick 50.

**[Démiurge](https://github.com/CLMNTGQ/Demiurge)** has completed its [first articulated crossing](https://github.com/CLMNTGQ/Demiurge/blob/main/CROSSING.md). The simulator reproduces fixed-step runs but fails its 5 mm terminal drift criterion. All study scores here still use the original two-tile setup. No new plate trajectories enter these models.

[Paper source](paper/main.tex) · [Future protocol and limits](nextstep.md) · [Research archive](revision/README.md)

<details>
<summary>Research notes and credits</summary>

[Simulation protocol](research/microduck-sim/README.md) · [Architecture decisions](ADR/README.md) · [AI decisions](AIDR/README.md) · [Earlier project overview](https://github.com/CLMNTGQ/probe-or-step/blob/b8738321a59688c5b0f17ec7e2d482e9619e661d/README.md)

MicroDuck model © [Pollen Robotics](https://github.com/pollen-robotics/microduck_rl). MuJoCo renderings under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

</details>
