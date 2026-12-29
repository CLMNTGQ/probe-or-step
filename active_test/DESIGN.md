# Does an extra reading require a different launch?

29 December 2026 · Development protocol before simulating these branches · [Previous experiment](../fixtures/README.md) · Source [41d22c4](https://github.com/CLMNTGQ/probe-or-step/commit/41d22c4a51b522c8dc9958a49ba85f1df4b3f52f)

## Question

A hidden spring engages above 10 mm. A stronger initial movement can make its presence observable before the correction. Does paying for the later observation ever justify leaving **every** optimal free launch? A simpler explanation is that the same movement would already have been chosen for the goal, or that a free bit suffices. Separate the value of the reading, the value of a different movement, and observability. This is a known-equations decision problem. No training or robot trials.

## Mechanics and observations

Keep [the original decision timing](../fixtures/DESIGN.md). The agent knows the equations, candidate worlds, assumed prior, link, mass, goal and fee. Initial displacement and stored deformation are zero. Only the presence of the 260 N/m threshold spring is unknown. Use a horizontal guide in SI units, with primary mass 0.55, 1 or 1.45 kg and nominal stiffness k = 200 N/m. For position x, velocity v and internal displacement r, use

- x′ = v, r′ = (x − r)/0.16.
- m v′ = −k x − 3 v − 80(x − r) − 260 b max(0, x − 0.010) − F. The hidden indicator b is 0 or 1.
- F = 0 without a link. With the link locked, F = 95 x + v. With a mobile second mass, F = 95(x − y) + v − w, y′ = w, 0.45 w′ = F − K y − 1.2 w with K = 35, 140 or 560 N/m. The secondary mass starts at rest.

Choose the initial velocity and whether to buy before moving. Use 0, 0.15, 0.24, 0.42, 0.50 and 0.60 m/s. This includes waiting and the original source and query speeds. The free bit at 40 ms and optional bit at 100 ms independently threshold noisy displacement at the assumed midpoint between both worlds for that launch, with Gaussian standard deviation 1.5 mm. At 100 ms, immediately after observing, add a velocity correction from −0.60 through +0.60 m/s in 0.05 increments. Continue from the full state to 200 ms. Success means being within 2.5 mm inclusive of −10 mm or +10 mm. All 25 corrections count, including no correction. No movement cost. As a secondary constraint, repeat the decision with a maximum launch of 0.42 m/s, excluding 0.50 and 0.60 for all methods. No safety interpretation of that cap.

## Comparisons

For each launch v, calculate F(v), the best expected success after observing the free bit, and B(v), the best with both bits. Integrate exact bit probabilities and choose a correction maximizing expected success for each packet. Report waiting, no reading, no correction, perfect knowledge at correction, the free score of the chosen paid launch and a conditional exchange of the purchased bit among states with the same free bit at that launch, keeping its decoder fixed. A separate null makes that second bit independent of the hidden world. Report whether either world exceeds 10 mm through 100 ms, the smallest tested launch that activates the spring, the smallest one that can improve net success over every free plan and the smallest one meeting the strict launch-change criterion. The latter two include the exchange control.

Let S contain **all** maximizers of F. Let C be the fee in probability units. The purchase advantage is max B − C − max F. The additional value of leaving S is max B − C − max(max F, max B over S − C). This grants each optimal free launch the same optional purchase, charging once. For the strict test also require max B − C to beat the conditional exchange at the selected launch. Report positive margins only above 10⁻¹² in probabilities. Retain all free ties within that tolerance. For reporting use the smallest index for other ties and decline on purchase ties. Recount the earlier stiffness and relaxation cases from their archived launch table with this tie rule as a historical control.

Use known priors p = P(b = 1) of 0.1, 0.5 and 0.9 and fees of 0, 1, 5 and 10 percentage points. At equal prior and five points also freeze the entire nominal policy, including thresholds, launch, decision and correction map. Evaluate at all nine combinations of true p in the same grid and k in 180, 200 and 220 N/m. Compare to the frozen free policy and the optimal policy for each true setting, reusing the nominal measurement thresholds so both face the same sensor. Record regret and any reversal. These stresses are deterministic, with no tuning.

## Stop rule

Primary criterion at p = 0.5, five points and the full launch menu. Require one single link setting for which leaving S has strictly positive value and beats conditional exchange for **both** goals at **all three** masses. If this fails, report any narrower instances without claiming general active exploration. Require unchanged binary outcomes and five-point purchase and launch-change decisions between 0.5 and 0.25 ms RK4, exact reversal of hidden-world order, agreement with the original uncoupled simulator without correction and no benefit from the uninformative bit. Retain any instability as a hold. Never change fees, goals or launch options in response to results.

The 2, 5, 8 and 12 January 2027 reviews concern reproducibility, independent evidence, attribution and the stopping decision. A1, the robot and any transfer remain separate. Predictions from an uncorrected 200 ms trajectory cannot score these branches.
