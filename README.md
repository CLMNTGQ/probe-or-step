# Probe-or-Step

Probe-or-Step studies how MicroDuck, a biped simulated in MuJoCo, chooses between walking directly toward a goal and taking an exploratory step to test the ground.

**Study 02** · [When Is an Exploratory Step Worth Taking? (PDF)](paper/main.pdf)

## Research question

Can the robot tell before moving whether the information gained from a test step will improve its next decision enough to justify the cost?

## Current status

**The movement itself explains most of the benefit.** At a five-point cost, [all 68 selected turns](revision/switch.md) still beat the free alternative when we withheld the reading.

A [motor friction error](sweep/MOTOR-AUDIT.md) limits these findings. The [benefit of paying for the reading](revision/price_intervals.md) remains unconfirmed.
