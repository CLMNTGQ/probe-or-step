# Annotated reading list

[Thesis options and comparison](PHASE2.md) · [Full author lists and reading depth](references.csv)

Years refer to the linked publication or the first arXiv submission when the record is a preprint. The journal year is used for Hauskrecht. The final sentence of each entry describes a design implication for this project where relevant. These are working notes, not a manuscript bibliography.

## Decision analysis and dual control

**[1] Howard Raiffa, Robert Schlaifer (1961)** · [Applied Statistical Decision Theory](https://gwern.net/doc/statistics/decision/1961-raiffa-appliedstatisticaldecisiontheory.pdf#page=11)

Choosing whether to experiment belongs inside the decision problem. Include the opportunity to act immediately.

**[2] Ronald A. Howard (1966)** · [Information Value Theory](https://doi.org/10.1109/TSSC.1966.300074)

Information has value through its consequences. Entropy reduction alone cannot price a gesture.

**[3] A. A. Feldbaum (1960)** · [Dual control theory. I](https://www.mathnet.ru/php/archive.phtml?jrnid=at&option_lang=eng&paperid=12624&wshow=paper)

Dual control already treats a closed-loop action as both intervention and potential experiment.

**[4] Y. Bar-Shalom, E. Tse (1974)** · [Dual effect, certainty equivalence, and separation in stochastic control](https://ieeexplore.ieee.org/document/1100635/)

The dual effect and the distinction between active and passive adaptation predate neural control. Separate access to feedback from anticipating it.

**[5] Edgar D. Klenske, Philipp Hennig (2016)** · [Dual Control for Approximate Bayesian Reinforcement Learning](https://jmlr.org/papers/v17/15-162.html)

Approximate Bayesian control already reasons over future observations in finite time. Compare against a model that can do this.

## Beliefs, numerical approximation and action selection

**[6] Leslie Pack Kaelbling, Michael L. Littman, Anthony R. Cassandra (1998)** · [Planning and acting in partially observable stochastic domains](https://www.sciencedirect.com/science/article/pii/S000437029800023X)

The belief-state formulation supplies a reference for histories with imperfect observations. A learned embedding needs a separate sufficiency argument.

**[7] William S. Lovejoy (1991)** · [Computationally Feasible Bounds for Partially Observed Markov Decision Processes](https://doi.org/10.1287/opre.39.1.162)

Finite grids can bound policy loss. Use upper and lower bounds to check whether the preferred family of movements is resolved.

**[8] M. Hauskrecht (2000)** · [Value-Function Approximations for Partially Observable Markov Decision Processes](https://arxiv.org/pdf/1106.0234)

Interpolation and nearest-neighbour approximation have different guarantees. Treat the choice of approximation as a source of uncertainty in the decision.

**[9] Joelle Pineau, Geoff Gordon, Sebastian Thrun (2003)** · [Point-based value iteration: An anytime algorithm for POMDPs](https://ijcai.org/proceedings/2003/146)

Representative beliefs permit approximate planning. Evaluate policies both on common beliefs and on those they actually reach.

**[10] R. Platt et al. (2010)** · [Belief space planning assuming maximum likelihood observations](https://www.roboticsproceedings.org/rss06/p37.html)

Replacing future observations by a likely observation gives a concrete alternative to integrating over outcomes. This differs from erasing feedback.

**[11] Marc G. Bellemare et al. (2015)** · [Increasing the Action Gap: New Operators for Reinforcement Learning](https://arxiv.org/abs/1512.04860)

Action gaps govern the susceptibility of greedy choices to error. Evaluate both sides of a claimed change of action.

**[12] Zakariya Laouar, Qi Heng Ho, Zachary Sunberg (2026)** · [Leveraging the Value of Information in POMDP Planning](https://arxiv.org/abs/2604.01434)

VOIMCP selectively avoids observation branching when its computational value is low. A physical action also changes the state and spends time.

## Costly sensing and directed exploration

**[13] Colin Bellinger et al. (2020)** · [Active Measure Reinforcement Learning for Observation Cost Minimization](https://arxiv.org/abs/2005.12697)

A controller can learn a return net of sensing costs. Report costs on the same scale as task utility.

**[14] Merlijn Krale, Thiago D. Simão, Nils Jansen (2023)** · [Act-Then-Measure: Reinforcement Learning for Partially Observable Environments with Active Measuring](https://arxiv.org/abs/2303.08271)

Act-Then-Measure explicitly splits control from measurement. In the proposed physical setting the same movement performs both roles.

**[15] Tipakorn Greigarn, Michael S. Branicky, M. Cenk Çavuşoğlu (2019)** · [Task-Oriented Active Sensing via Action Entropy Minimization](https://pmc.ncbi.nlm.nih.gov/articles/PMC6857841/)

Choosing measurements by the uncertainty of future task actions is an established alternative to state entropy. Include an action-sensitive comparator.

**[16] Rein Houthooft et al. (2016)** · [VIME: Variational Information Maximizing Exploration](https://arxiv.org/abs/1605.09674)

VIME rewards learning about dynamics. It motivates an information-gain reference whose intrinsic reward is excluded from task evaluation.

**[17] Evan Zheran Liu et al. (2020)** · [Decoupling Exploration and Exploitation for Meta-Reinforcement Learning without Sacrifices](https://arxiv.org/abs/2008.02790)

DREAM tackles the dependence between useful exploration and effective exploitation. Vary continuation sensitivity without changing sensor quality.

**[18] Wen-Hua Chen, Callum Rhodes, Cunjia Liu (2020)** · [Dual Control for Exploitation and Exploration (DCEE) in Autonomous Search](https://arxiv.org/abs/2012.06276)

DCEE reasons over hypothetical measurements and task progress together. Mixed-purpose motion by itself is established.

## Task-oriented identification and embodied probing

**[19] Andrew Wagenmaker, Max Simchowitz, Kevin Jamieson (2021)** · [Task-Optimal Exploration in Linear Dynamical Systems](https://arxiv.org/abs/2102.05214)

Task-dependent experiment design already has guarantees in linear systems. A robot example alone cannot establish priority.

**[20] Andrew Wagenmaker, Guanya Shi, Kevin Jamieson (2023)** · [Optimal Exploration for Model-Based RL in Nonlinear Systems](https://arxiv.org/abs/2306.09210)

Nonlinear task-dependent identification already prioritizes parameters that matter to controller loss. Distinguish offline design from spending one action inside a mission.

**[21] Annalisa T. Taylor, Thomas A. Berrueta, Todd D. Murphey (2021)** · [Active Learning in Robotics: A Review of Control Principles](https://arxiv.org/abs/2106.13697)

The survey separates objectives, measures of information and control methods. Use that distinction to specify what the system is optimizing.

**[22] Jacky Liang, Saumya Saxena, Oliver Kroemer (2020)** · [Learning Active Task-Oriented Exploration Policies for Bridging the Sim-to-Real Gap](https://www.roboticsproceedings.org/rss16/p085.html)

Task-directed experiments support identification before manipulation. Test whether a special action is worthwhile when routine motion supplies evidence too.

**[23] Marina Y. Aoyama et al. (2025)** · [Poke and Strike: Learning Task-Informed Exploration Policies](https://proceedings.mlr.press/v305/aoyama25a.html)

Poke and Strike uses policy sensitivity and an uncertainty-based stopping rule. Novelty requires more than deciding when exploration ends.

**[24] Nikhil Sobanbabu et al. (2025)** · [Sampling-based System Identification with Active Exploration for Legged Sim2Real Learning](https://proceedings.mlr.press/v305/sobanbabu25a.html)

SPI-Active optimizes Fisher information in legged calibration. Compare identification accuracy and downstream return separately.

**[25] Tianhao Zang et al. (2026)** · [GAUGE: Planner-Conditioned Active Calibration of Opaque Quadruped Velocity Interfaces](https://arxiv.org/abs/2609.32154)

GAUGE conditions active calibration on planned command use and revisits calibration after shifts. Compare against task-aware recalibration.

**[26] Huaze Liu et al. (2026)** · [TAPNAV: Humanoid Navigation through Tactile Active Perception](https://arxiv.org/abs/2610.10748)

TAPNAV uses contact for localization during humanoid navigation. A tactile probe in locomotion is already an established experimental idea.

## Adaptation and change detection

**[27] Wenhao Yu et al. (2017)** · [Preparing for the Unknown: Learning a Universal Policy with Online System Identification](https://arxiv.org/abs/1702.02453)

UP-OSI infers dynamics from recent history. It provides a control that can adapt without an explicit decision to buy information.

**[28] Ashish Kumar et al. (2021)** · [RMA: Rapid Motor Adaptation for Legged Robots](https://arxiv.org/abs/2107.04034)

RMA uses a base policy and adaptation module for fast legged control. A matched adaptation baseline should see the same deployable history.

**[29] Ryan Prescott Adams, David J.C. MacKay (2007)** · [Bayesian Online Changepoint Detection](https://arxiv.org/abs/0710.3742)

Bayesian run-length inference provides a reference for detecting a change rather than always replacing memory.

**[30] Reda Alami, Mohammed Mahfoud, Eric Moulines (2023)** · [Restarted Bayesian Online Change-point Detection for Non-Stationary Markov Decision Processes](https://arxiv.org/abs/2304.00232)

Restarted detection in nonstationary MDPs connects false alarms and delay to control. Include stable intervals and hidden changes.

## Predictive models, planning and evaluation

**[31] Alexey Dosovitskiy, Vladlen Koltun (2016)** · [Learning to Act by Predicting the Future](https://arxiv.org/abs/1611.01779)

Predicting measurements allows goals to vary at test time. Reusing forecasts across goals is an existing idea.

**[32] Danijar Hafner et al. (2018)** · [Learning Latent Dynamics for Planning from Pixels](https://arxiv.org/abs/1811.04551)

PlaNet couples learned latent dynamics to online planning. Compare learned prediction to the downstream planner independently.

**[33] Michael Janner et al. (2019)** · [When to Trust Your Model: Model-Based Policy Optimization](https://arxiv.org/abs/1906.08253)

Short branched rollouts address model bias. Distinguish the duration of learned predictions from total execution time.

**[34] Danijar Hafner et al. (2019)** · [Dream to Control: Learning Behaviors by Latent Imagination](https://arxiv.org/abs/1912.01603)

Dreamer learns behaviors through latent imagination. A successful imagined trajectory alone does not isolate a sensing benefit.

**[35] Christopher Grimm et al. (2020)** · [The Value Equivalence Principle for Model-Based Reinforcement Learning](https://arxiv.org/abs/2011.03506)

Value equivalence concerns Bellman updates for specified policies and functions. Ask whether equivalence extends to altered observation channels.

**[36] Nicklas Hansen, Xiaolong Wang, Hao Su (2022)** · [Temporal Difference Learning for Model Predictive Control](https://arxiv.org/abs/2203.04955)

TD-MPC uses a short learned rollout and terminal value. A long task need not require equally long latent rollouts.

**[37] Mahmoud Assran et al. (2023)** · [Self-Supervised Learning from Images with a Joint-Embedding Predictive Architecture](https://arxiv.org/abs/2301.08243)

I-JEPA predicts representations of masked image regions. It motivates a representation objective, without establishing active sensing.

**[38] Mido Assran et al. (2025)** · [V-JEPA 2: Self-Supervised Video Models Enable Understanding, Prediction and Planning](https://arxiv.org/abs/2506.09985)

V-JEPA 2 extends latent prediction to action-conditioned planning on robots. The present input and training regimes are different.

**[39] Gaoyue Zhou et al. (2024)** · [DINO-WM: World Models on Pre-trained Visual Features enable Zero-shot Planning](https://arxiv.org/abs/2411.04983)

DINO-WM optimizes actions using predicted visual features. Factor the representation, cost and optimizer when interpreting transfer.

**[40] Kaixuan Yin et al. (2026)** · [Measuring the Planner in Latent World Model Evaluation](https://arxiv.org/abs/2611.41001)

Changing the search procedure can shift world model benchmarks with the model fixed. Isolate whether the solver changes the inferred reason for a movement.
