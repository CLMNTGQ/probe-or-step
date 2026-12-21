# Probe-or-Step

**[Read the paper (PDF)](paper/main.pdf)** · *When Is an Exploratory Step Worth Taking?*

MicroDuck can walk toward its goal or first pivot to test the ground. Can a world model predict **when the information from that pivot is worth the time it costs**?

We replay alternative moves from identical starting states in MuJoCo and study simulated pushing separately. We measure whether feedback improves the next action and whether anticipating that benefit changes the first action.

**Paper result.** In 256 paired comparisons on one walking task, feedback increased the number of successes **from 221 to 247**. All 26 additional successes came from better follow-up actions. Anticipating feedback never changed the first move in this experiment.

![MuJoCo replay of MicroDuck walking directly and pivoting first. Both branches start from the same state and execute the same subsequent turn and hold.](research/microduck-sim/mujoco-replay.jpg)

**Follow-up.** With [100 ms more time to correct](revision/correction_window.md), a probe revealed which turn would work in 2 of 32 starts. The controller using sensor history missed both opportunities.

**Companion paper · Study 1.** [Physical-JEPA](https://github.com/CLMNTGQ/Physical-JEPA/blob/main/paper/main.pdf) asks what a robot can predict from past experience before trying a new combination of payload and floor.

[Reproduce the walking result](research/geometry-probe/README.md#reproduce) · [Further experiments](revision/README.md) · [Paper source](paper/main.tex) · [Next steps](nextstep.md)

<details>
<summary>Research notes and credits</summary>

[Simulation protocol](research/microduck-sim/README.md) · [Architecture decisions](ADR/README.md) · [AI decisions](AIDR/README.md) · [Earlier project overview](https://github.com/CLMNTGQ/probe-or-step/blob/b8738321a59688c5b0f17ec7e2d482e9619e661d/README.md)

MicroDuck model © [Pollen Robotics](https://github.com/pollen-robotics/microduck_rl). MuJoCo renderings under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

</details>
