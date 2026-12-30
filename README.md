# Probe-or-Step

Probe-or-Step studies how MicroDuck, a biped simulated in MuJoCo, chooses between walking directly toward a goal and taking an exploratory step to test the ground.

**Study 02** · [When Is an Exploratory Step Worth Taking? (PDF)](paper/main.pdf)

## Research question

Can the robot tell before moving whether the information gained from a test step will improve its next decision enough to justify the cost?

## Current status

A paid reading helped in 10 of 24 stiffness cases at equal odds and a five-point fee. Across [78 controlled contexts](headroom23/README.md), at least one optimal free movement stays optimal with both readings. **None requires a different first step.**

[ADR](ADR/README.md) · [AIDR](AIDR/README.md) · [Decision history](docs/decision-history.md)
