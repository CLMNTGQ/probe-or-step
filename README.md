# Probe-or-Step

Probe-or-Step studies how MicroDuck, a biped simulated in MuJoCo, chooses between walking directly toward a goal and taking an exploratory step to test the ground.

**Study 02** · [When Is an Exploratory Step Worth Taking? (PDF)](paper/main.pdf)

## Research question

Can the robot tell before moving whether the information gained from a test step will improve its next decision enough to justify the cost?

## Current status

**The value of the reading remains unproven.** In the [historical study](revision/switch.md), all 68 selected turns still beat the free alternative when the reading was withheld.

On [one simulator test start](revision/resolution.md), changing the integration step changed which corrections succeeded in 22 of 60 contexts. New policy evaluation awaits validation of [Démiurge](https://github.com/CLMNTGQ/Demiurge/blob/main/CONTACT.md).
