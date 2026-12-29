# Does one extra displacement reading pay for a correction?

28 December 2026 · Development design fixed before evaluating the oscillator. The historical [motor issue](../sweep/MOTOR-AUDIT.md), [incremental reading audit](../revision/increment.md) and [correction-set audit](../revision/menu-transfer.md) are known. This separate, fully enumerated task uses a known physical law, a known prior and ideal velocity impulses. It does not consume any A1, walking or pushing seeds.

## Question and limits

Can a late measurement improve the probability of reaching two different goals enough to repay a five-point access fee, even after an earlier measurement is free? A simpler explanation is that the chosen launch, the public prior or a free observation already permits a useful correction. Distinguish a change in spring stiffness from a change in relaxation time at fixed stiffness. The exact model is granted to the decision maker. A positive result would establish an opportunity under these assumptions. It would establish neither a learned advantage nor a requirement to use a world model.

## Mechanical trials

Use the shared four-level oscillator in SI units. The initial state is rest at zero apart from a commanded launch velocity. The moving mass m is public. For compression x, velocity v and memory r, the restoring force is kx + 3v. Add 80(x − r) at level 1 and above, where r relaxes toward x with time constant τ. Add 260 max(x − 0.010, 0) at level 2 and above. Level 3 also applies a force F = 95(x − y) + v − w to a second mass of 0.45 kg and −F to the first, with second-mass acceleration (F − 140y − 1.2w) / 0.45, y its position and w its velocity. No external force after the impulses.

- Masses 0.55, 1 and 1.45 kg are separate exposed engineering conditions. Levels 0–3 are public. The two hidden worlds have stiffness 100 or 340 N/m at fixed τ = 0.16 s, or τ = 0.04 or 0.28 s at fixed k = 200 N/m. In the latter pair level 0 is an exact null because r cannot affect x.
- Launch at 0, 0.24, 0.42 or 0.60 m/s. At 100 ms add one correction in −0.60 through +0.60 m/s in steps of 0.05, including zero. Continue from the full state to 200 ms. Each motion is available with or without payment. Zero launch allows waiting, zero correction permits uninterrupted motion, both zero preserve rest.
- Two signed goals at −10 and +10 mm. Success requires terminal displacement within 2.5 mm inclusive. No energy penalty. The fee applies to information only.
- Use RK4 at 2 ms and repeat at 1 ms. Check that the uncorrected 40, 100 and 200 ms readings match the original simulator and the order of the worlds has no effect. Report maximum position differences and success flips over all branches. Require unchanged binary outcomes and five-point purchase decisions before interpreting a positive result. No settings adjusted after scoring.

## Information and exact scoring

Choose launch and whether to buy before moving, knowing the law, mass, goal, level, unordered physical alternative set, prior and fee. The ordered worlds above have probabilities 1−p and p for p ∈ {0.1, 0.5, 0.9}. The settled position is identical. A free displacement bit at 40 ms and a purchased bit at 100 ms before correction report whether x plus independent zero-mean Gaussian noise exceeds the midpoint of the two predicted positions at that instant. The standard deviation is 1.5 mm. The thresholds are computed from both candidates for every launch without using the true world. These idealized known likelihoods make noise integration exact. Success is scored from the physical trajectory without measurement noise.

For each allowed packet value, choose the correction maximizing the sum of prior times bit likelihood times success over both worlds. Sum those maxima to get gross expected success. Compare with the same motion and free bit alone, no bits, no correction, no initial motion, and perfect state knowledge. Separately exchange the paid bit conditionally on the entire free bit, using its exact posterior mixture and the unchanged two-bit rule. This breaks its link to the world while preserving the joint distribution of reported bits. Compare against its gross success as a stronger unpaid control. The best free first choice can use any launch. Subtract the fee once from the best two-bit success. Report the resulting difference from the best free first choice, including losses. Select the lower index on action or launch ties, decline purchase on ties. Use a numerical tie tolerance of 1e−12 in probabilities.

## Decision rule

Primary question for this synthetic screen only. At p = 0.5 and a five-point fee, does a single contrast and level have positive net gain over the best free launch and the matched conditional exchange on **both** goals at **all three** masses? Require numerical agreement above. Report every contrast, level, mass and goal. Show the prior sensitivity at fees 0, 1, 5 and 10 points. A negative result stops a general two-goal claim. Retain any narrower instances as development checks only. The null must have zero incremental gross value and decline every positive fee. No training, hyperparameter selection, policy transfer or change to the robot study.

29 December 2026 · Review the numerical agreement, conditional null and information boundary. 2 January 2027 · Decide whether independent replication under uncertain mechanics is warranted. No confirmation families or new robot trajectories are authorized.
