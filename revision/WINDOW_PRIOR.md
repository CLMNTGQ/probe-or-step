# Priority check for the decision to buy a movement

14 December 2026 · Phase 3 · [source records and abstracts](RECOVERY_PRIOR.md) · [design](WINDOW_DESIGN.md) · [feasibility decision](WINDOW.md)

**Decision.** Remove general priority claims for a value-of-information bound, anticipating future feedback, preserving feasibility or withholding sensor readings. A finite calculation is useful for rejecting experiments before training. Establishing a transferable prediction that changes robot decisions would require new evidence.

## Methods compared

The linked manuscripts were checked at the sections below, including relevant available appendices. This is a targeted comparison. A complete citation search, full access to the first paper and an independent novelty assessment remain open.

| Source and sections | Intervention and information available | Objective, cost or guarantee | Consequence for our design |
|---|---|---|---|
| M. W. Merkhofer (1977), [The Value of Information Given Decision Flexibility](https://doi.org/10.1287/mnsc.23.7.716) | Decision alternatives may become restricted while information is being acquired. | Perfect information with undiminished flexibility provides a reference. Only the publisher abstract was accessible. | The connection between flexibility and information has priority. Leave detailed equivalence unresolved. |
| M. Whitmeyer (2026), [Making Information More Valuable](https://arxiv.org/pdf/2210.04418), v6, §§3, 4.1, 5.3, Appendix A | Change the payoff problem or add actions, compare the value of experiments over beliefs. | Theorem 3.1 compares convexity of indirect payoffs, Theorem 4.1 treats an added action. Theorem 5.3 and Proposition 5.8 address a fixed prior. | Our tolerance changes binary payoffs. Our sensor law and prior are fixed within one comparison. Standard payoff geometry already explains the fixed-motion gain. |
| G. Flaspohler, N. A. Roy and J. W. Fisher III (2020), [Belief-Dependent Macro-Action Discovery in POMDPs using the Value of Information](https://groups.csail.mit.edu/rrg/papers/flaspohler_neurips_2020.pdf), §4.1, Eqs. 3–5, §§5–6, [supplement A–D](https://proceedings.neurips.cc/paper/2020/file/7f2be1b45d278ac18804b79207a24c53-Supplemental.pdf) | Optimize future decisions with and without feedback, chaining actions where feedback is of little value. Both backups optimize the action. | Thresholding and belief coverage enter the regret analysis under regularity assumptions. Experiments include tracking. | A short planning horizon with movement costs already covers the optimized value gap. Counting which refusals become purchases needs action identities in addition to that scalar gap. |
| A. Majumdar, Z. Mei and V. Pacelli (2022, v5 2023), [Fundamental Limits for Sensor-Based Robot Control](https://arxiv.org/pdf/2202.00129), §§IV–V, Eqs. 4, 8–10, Theorems 1–2, Table I and Appendix A | Bound achievable reward from the observation channel and open-loop optimum. | Inversion of an information bound for bounded rewards, extended to multiple stages. | With a fixed motion the total variation bound is attained exactly in the conflicting feasible case, as shown below. A reward ceiling alone does not count changes of action. |
| A. Krishna, E. S. Hu and D. Jayaraman (2025), [The Value of Sensory Information to a Robot](https://proceedings.iclr.cc/paper_files/paper/2025/file/e1126028d9f1f69c13571ec462084d31-Paper-Conference.pdf), §§3–5, Appendices A.3 and H | Reset to the same decision state, withhold observations over a horizon, restore feedback. Includes disagreement measures and event-triggered sensing. | Regret under observation loss, with test-time sensing costs examined separately. | Reusing simulator states and measuring sparse sensing value are established. Separate permission before choosing from masking after the motion. |
| M. Y. Aoyama, J. Moura, J. Del Aguila Ferrandis and S. Vijayakumar (2025), [Poke and Strike](https://proceedings.mlr.press/v305/aoyama25a.html), [paper](https://raw.githubusercontent.com/mlresearch/v305/main/assets/aoyama25a/aoyama25a.pdf) §§4.2–4.5, Eqs. 1–3, Appendices A.2, B.2, C.6 and D | Vary privileged physical estimates to calibrate task sensitivity, then use an online estimator and uncertainty-based stopping. | Penalizes leaving the feasible workspace. Reports simulation transfer from Isaac Lab to PyBullet and robot experiments. | Feasibility after exploration and task-specific stopping are already explicit. Compare against a training-calibrated uncertainty rule under a new task requirement at equal price. |
| L. Yuan and R. Holladay (2026), [I Won't Know Until I Try](https://arxiv.org/pdf/2610.33959), v1, §§V–VII, Algorithm 1 and Tables I–III | Plan optimistic interactive checks. Verify the remaining plan and bridge to a usable continuation or replan. | Task completion and computation across domain difficulty, with FR3 demonstrations and discussion of goal pruning. | Loss of a viable continuation after exploration is known. Assess a prediction made before contact on every branch, keeping the terminal requirement fixed including on failure. |

## Two reductions that limit novelty

**Indirect payoff.** Hold the motion fixed. For prior probability $p$ of world 1, terminal indicators $y_{wu}$ and plans $u$, the optimized blind payoff is

$$V(p)=\max_u\{(1-p)y_{0u}+py_{1u}\}.$$

Information gives the expected posterior payoff minus the prior payoff. If one world is unreachable or both admit a common successful plan, $V$ is affine on the unit interval. If each admits a plan but none works in both, $V(p)=\max(p,1-p)$. Under equal prior weights, summing over the observation gives $(1+T)/2$ in the latter case, with $T$ the total variation distance of the two observation laws. This is a direct finite decision problem. It requires no new general theorem.

**Tightness of a known robot performance bound.** Here is our specialization of the one-stage result of Majumdar, Mei and Pacelli. Take hidden world as state, continuation as action, observation laws $P_0,P_1$ and binary terminal reward. For total variation, their information term is

$$I_f=\inf_Q \tfrac12\{\mathrm{TV}(P_0,Q)+\mathrm{TV}(P_1,Q)\}=T/2.$$

The triangle inequality gives the lower bound. Choosing the midpoint distribution attains it. Total variation between Bernoulli laws is the absolute difference in means. Inverting at the blind optimum $B$ yields an upper bound $\min(1,B+T/2)$. In the conflicting feasible case $B=1/2$ and equality holds. A shared solution saturates reward at one. With at least one unreachable world and $T>0$ the bound is loose, since more information cannot create a feasible plan. The movement fee cancels for a fixed action. Reintroducing it and comparing all paid alternatives with direct continuation gives the [finite purchase interval](RECOVERY_WINDOW.md). Treat the interval as a diagnostic under stated assumptions.

## Claim and falsification ledger

| Candidate advance | Nearest counterexample | What would defeat the claim | Disposition |
|---|---|---|---|
| The fixed-motion gain requires a new information bound. | The two reductions above. | Existing results recover the gain for a binary conflict. | Drop. |
| A paid movement proves the robot sought information. | A motion can work even with its sensor masked. | The same choice remains optimal when denied the reading. | Drop. In walking 21 of 22 purchases at the original goal already occur blind. |
| Adjusting one shared tolerance suffices for the proposed two-task feasibility test. | Different paired starts require different acceptable errors. | Even perfect readings fail to induce 10% switches at any shared tolerance in either task. | Rejected on the walking archive. |
| The paired switch fraction upper-bounds purchases by a partially informed controller. | A bit can identify a hidden start as well as a hidden member. | A public rule switches more frequently under identical actions and costs. | Drop. The empirical public-cell reference and the analytical counterexample both show the distinction. |
| Predicting the response and terminal outcomes jointly can improve movement choice on unseen physical requirements. | A calibrated stopping rule, direct joint predictor or local Bayes may match it. | Failure under matched inputs and movement-only swaps, or disappearance with denser commands. | Untested. The current design failed before model comparison. |
| A latent rollout or JEPA objective is responsible for a transferable gain. | A one-pass joint predictor or an otherwise matched rollout without the additional loss. | Matched ablations reproduce the gain, or the apparent advantage depends on the downstream reader. | Untested. No attribution. |

## Independent review still needed

An independent reviewer should try to reduce the remaining prediction to a standard two-step belief backup with the same observations and price. Identify the closest prior experiment that predicts both changes of decision under unseen tolerances, then test whether the same behavior is recovered by a task-calibrated rule. A priority claim requires an operational difference that survives this comparison. No independent review has been obtained.
