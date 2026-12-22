# Probe-or-Step

**[Read the paper (PDF)](paper/main.pdf) · Study 02 · When Is an Exploratory Step Worth Taking?**<br>
**Question.** Before moving, can a robot predict whether testing the floor will repay its cost?<br>
**Method.** Check net gain Δ, packet value and regret on an exact binary task and paired MicroDuck simulations in MuJoCo.<br>
**Result.** At a five-point cost, predicted gain averaged −7.19 points and observed gain −7.61. The arc beat forward motion in 62 of 144 settings and a fitted fixed command in **none**.<br>
**Limit.** Only 32 evaluation families were reused across the grid. No untouched confirmation or hardware trial was run.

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
