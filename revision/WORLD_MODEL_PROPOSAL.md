# How late can a measurement still change the outcome?

**Proposal for discussion · 12 December 2026 · Simulation.** A1 remains the approved question. The primary criterion is unchanged. No protocol freeze, data collection or seed selection has taken place.

## Design decision

The robot has a quick estimate at no cost. It can pay for immediate access to a more precise measurement that will become free after a known delay. Before seeing the measurement, can it predict whether waiting will cost it an opportunity to correct its movement, without recalibrating on the new task?

The price of early access is an experimental penalty. The latency and cost of onboard processing remain to be measured on hardware. In the initial A1 design the packet could be lost permanently. Retain that version as a control.

In the [continuation experiment](MENUS.md), the mean advantage of Bayesian computation over information gain calibrated per pair was about 0.016 points in each task. Only one of 21 pushing pairs passed the proposed feasibility screen. Local calibration can capture almost all the useful structure. The predictors learned terminal outcomes for familiar commands. The contribution of simulating several successive actions remains to be isolated.

## 1. Construct two futures from the same past

Record the initial contact sequence and the precise packet once. Clone the simulator, actuator states, memory and exogenous noise. Assign several task plans to the same state. At purchase time, all policies see the fast observation history, available commands, geometry, delivery delay, price and announced goals. Withhold the precise measurement, true support, recoverability labels and future random draws from every policy.

| Task | A correction remains possible | A correction would come too late |
| --- | --- | --- |
| MicroDuck in MuJoCo | After the same first footfall, several more steps remain to adjust heading before reaching the target. | An intermediate gate requires preparing the turn before the next precise update. |
| Sliding object | After the same initial impulse, further contacts can slow or redirect the object before it reaches the target. | A passage or braking constraint requires preparing the correction sooner. |

Keep the number of decisions, total time, initial command set and observation process fixed. Cross geometries, delays and constraints. Include settings where different dynamics change the correct decision at the same width, delay and distance. Compare with a rule that uses only the time left before the crossing. An instruction that directly reveals the correct answer invalidates the interpretation.

Start with familiar commands in unseen sequences. Then isolate, in order, a new amplitude, a new physical property and a change of goal announced during the episode. If the future goal is unknown, give every model the same distribution. Never reveal the realized goal before the announcement.

## 2. Measure what waiting costs

Let $V(d)$ be the highest expected success before fees when the same packet recorded at the start is revealed immediately before decision $d$. Keep the rule for all other observations fixed. Write $V(\infty)$ for the case where the packet is never revealed. With perfect memory and identical action rights, a policy that learns the information earlier can ignore it until the later delivery time. Thus $V(d)\geq V(d+1)$. This ordering holds at the optimum. If an imperfect learned controller violates it, report its raw values.

$$
G(D)=V(0)-V(D)=\sum_{d=0}^{D-1}\big[V(d)-V(d+1)\big].
$$

Each term gives the cost of one additional step of delay. Pay when $G(D)$ exceeds the price. Evaluate complete loss of the packet separately, since $V(0)-V(\infty)$ answers a different question. In simulation, reveal exactly the same timestamped packet in both branches. Restore the initial state, then allow actions to diverge after receipt. When using a common continuation policy, report its own realized gain under the two schedules. Keep this estimate distinct from the optimum.

### A checkable analytical example

Consider two equally likely supports, a perfect measurement and a single consequential decision that requires distinguishing the supports. A wrong decision fails and a correct one succeeds. The measurement becomes free just before the second decision.

- In the first scenario, only the second decision determines success. Waiting succeeds with probability 1.
- In the second, the first decision already determines success. Waiting succeeds with probability 1/2.

Buying succeeds in both scenarios. Immediate information gain is one bit in each case, yet the value of early access is zero in the first scenario and half a unit of utility in the second. For any price strictly between those values, the preferred decision reverses across scenarios.

If the two scenarios are equally likely, a rule that ignores the scenario loses at least $\min(c,1/2-c)/2$ relative to an informed decision, for prices $c$ between 0 and 1/2. Always buying wastes $c$ in half the cases. Always waiting loses $1/2-c$ in the other half. Any independent randomization mixes these two outcomes. This bound does not apply to a direct predictor that observes the same constraints. It can solve the problem without simulation.

### Quantitative check before training

On short tasks, enumerate contingent policies or solve a small belief-state problem using the same deployable information. Keep a support-aware reference as a separate upper bound. Check that both trajectories are feasible on each support and that some scenarios reverse the preferred decision at a common price. Publish the distribution of $G$, failures and exclusions. Retain A1’s discrimination thresholds where applicable. If the timing oracle adds almost nothing over the best simple rule, stop before training the network.

## 3. Build the model and its strongest competitor

1. **Latent state.** Encode the history of commands, joint positions, velocities and contacts. Distinguish beliefs about persistent physical properties from rapidly changing motion. Learn to predict action-conditioned future representations from trajectories independent of the future measurement price. Allow for several physical hypotheses consistent with the past. Check prediction spread and calibration.
2. **Two delivery schedules.** Sample the same physical hypothesis and exogenous innovations for both branches. Simulate policies that can change commands once the measurement arrives. Hide the hypothesis used to sample a trajectory from the planner. Scenarios with identical observable histories must share commands. Optimizing each scenario separately with knowledge of the true support would create an artificial oracle.
3. **Predict consequences.** Compare expected returns under immediate and delayed delivery. Reuse the learned transitions when geometry, target or constraints change. First assess the purchase decision with a common fixed downstream policy. Then evaluate the full closed-loop system separately.
4. **Direct competitor.** Train a network of matching capacity on the same signals, task descriptions and examples with and without information. Let it predict gain directly, with a representation of future commands and identical auxiliary training. To isolate latent simulation, share the encoder and replace only the rollout at inference with this direct head. Also train a standalone version.
5. **Other baselines.** Compare a Bayesian filter with fitted physical dynamics, direct future-state regression, task-conditioned information gain, a recurrent policy, RMA-style adaptation, always pay and always wait. Each may use the covariates of the new scenario. For zero-shot evaluation, forbid fitting to its outcomes. Report a separate adaptation curve under equal budgets. Cap latency and model calls, then publish actual costs.

## 4. An experiment that could refute the model’s value

Keep A1 unless a replacement is approved. If the question shifts to demonstrating the benefit of latent simulation, the **single candidate comparison** is the rollout model against the matched direct head, with no calibration trajectory on the held-out combinations. Comparisons with physical and Bayesian baselines delimit practical relevance.

Measure the paired difference in success net of the price paid. Match compute capacity and apply separate latency caps. A lead over the direct head cannot justify deployment costs if a simpler method performs equally well for less. The proposed minimum margin is one net point, as in A1. Justify it against the compute budget and value of a success before any freeze. To claim practical value, require the lower bound to exceed the margin on each task. Size the study under an alternative strictly above that margin. The previously proposed 128 starts do not carry over.

Reserve entire scenario families and combinations of constraints as well as starts and training seeds. Assess uncertainty at all three levels. Recalculate power in development simulations, controlling the false positive rate and targeting joint power of at least 80%. Use at least five independent training runs and aim for sixteen if affordable. Limit secondary analyses and apply Holm’s correction. Examine horizons of 1, 2, 4 and 8 decisions, sampling budget and planner resolution.

| Observation | Supported conclusion |
| --- | --- |
| Replicated advantage over the direct network and simple alternatives, robust to cost | Practical value within the simulated families studied |
| Advantage over the direct network and a tie with Bayesian physics | Rollouts help within this architecture. The deployment choice remains open. |
| Advantage limited to previously calibrated contexts or a single domain | General transfer remains unproven. |
| No useful gain despite room for improvement under the oracle | A reference simulator could isolate a limitation of the method or planner. |
| No room for improvement under the oracle | The task cannot distinguish the approaches. |

## 5. Prior work limiting novelty

The original targeted review consulted primary sources and read the abstracts. It cannot establish priority.

- Merlijn Krale, Thiago D. Simão and Nils Jansen, 2023. [Act-Then-Measure: Reinforcement Learning for Partially Observable Environments with Active Measuring](https://tdsimao.github.io/assets/pdf/Krale2023act.pdf). Separating control from measurement and evaluating the measurement explicitly have clear precedents.
- Marina Y. Aoyama, Joao Moura, Juan Del Aguila Ferrandis and Sethu Vijayakumar, 2025. [Poke and Strike: Learning Task-Informed Exploration Policies](https://proceedings.mlr.press/v305/aoyama25a.html). Prior work has studied physical exploration before a hard-to-reverse action and the decision to stop exploring.
- Mido Assran and coauthors, 2025. [V-JEPA 2: Self-Supervised Video Models Enable Understanding, Prediction and Planning](https://arxiv.org/abs/2506.09985). Action-conditioned latent prediction has already been used for robot planning.
- Zakariya Laouar, Qi Heng Ho and Zachary Sunberg, 2026. [Leveraging the Value of Information in POMDP Planning](https://arxiv.org/abs/2604.01434). The problem of selecting observations to process during planning already has an explicit formulation.

The proposed contribution is to test whether a single model can predict **when a delay eliminates a possible correction** and transfer that prediction to new sequences without local recalibration, against a direct alternative with exactly the same information.
