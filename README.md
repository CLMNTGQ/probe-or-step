# Probe-or-Step

Probe-or-Step studies how MicroDuck, a biped simulated in MuJoCo, chooses between walking directly toward a goal and taking an exploratory step to test the ground.

**Study 02** · [When Is an Exploratory Step Worth Taking? (PDF)](paper/main.pdf)

## Research question

Can the robot tell before moving whether the information gained from a test step will improve its next decision enough to justify the cost?

## Current status

**The value of the reading remains unproven.** At a five-point cost, the [historical sensor rule](revision/channels.md) beat both controls at identical motion in 0 of 720 queries across both blocks. New policy evaluation awaits [stable corrections](revision/resolution.md) in [Démiurge](https://github.com/CLMNTGQ/Demiurge/blob/main/nextstep.md).
