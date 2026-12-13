# Can the model tell when its predictions need correction?

**13 December 2026 · Phase 3 · exploratory simulation.** Development plan recorded before generating these outcomes. This extends [the hybrid pilot](HYBRID.md). A1, the manuscript and all prior studies remain unchanged.

## Decision and falsification

An adaptive controller should predict the consequences of new measurements, use them to update its state and improve net utility under dynamics absent from calibration. The focal development contrast is adaptive JEPA-style prediction versus adaptive analytical Bayes on an equal-weight mixture of two unfamiliar laws. A higher score alone cannot identify better timing. Hold subsequent commands under a common controller when comparing the purchase rules. Separate detection, prediction, action selection and execution.

Retain the same pushing task, action IDs, 13 cm goal, 4.5 cm radius, two-second slots, noise and price 0.05. Start with command 1, then the ordinary command proposed by each frozen amendment 10 predictor on the first observation. After the second observation choose between continuing immediately and inserting command 7. Optimize two remaining ordinary commands jointly. The terminal utility is binary success minus the charge for the optional action. The measurement of command 7 remains hidden until the choice is made. Also evaluate keeping the motion and hiding its packet. No weights change during evaluation.

## Physical settings

Use 48 fresh mass and friction pairs uniformly sampled in the doubled box [0.64,1.28] kg × [0.095,0.275]. Share eight independent Gaussian noise sequences per pair, identical across laws, controllers and five paired initializations. The unit of physical replication is the pair. Every law stays stationary during an episode.

- Calibration check with linear drag β = 0.8 per second.
- Parameter shift with β = 2.4 per second, beyond training.
- New velocity law. Replace linear drag by opposing acceleration 2.4 v² in SI units.
- New directional law. With β = 0.8 reduce the magnitude of negative forces by 35 percent. Positive pulses and zero remain identical to calibration. This models directional actuation loss. It provides a negative control for observability.

Compare the last two laws separately and pooled. In the directional comparison isolate histories without a reverse command. Check identical observations, optional decisions and suffixes across matched worlds. For each such history compute whether a **single** plan succeeds under both laws for each branch. Bound the regret of an observer who knows the pair and the two candidate laws with equal probability but cannot tell them apart, relative to a law-aware oracle. Positive pulses alone cannot distinguish the two.

## Models and budget

Fit two versions of the same width-32 differentiable pulse model with a latent drag coordinate. Use 512 scrambled Sobol calibration points covering the full physical box and β from 0 to 1.6. Supply all eight noiseless response packets. Use the same five initializations and 300 full-batch AdamW steps at 0.003. Minimize standardized packet squared error, optionally adding 0.25 times cosine distance to an exponential-moving-average embedding of the realized packet (decay 0.99). As in amendment 13 the network predicts positive multiplicative corrections to drive, coast and displacement, conditional on a physical hypothesis and command. It does not get the actual evaluation parameters.

Each adaptive model represents a distribution over latent hypotheses. Begin with half the probability at calibration drag and half distributed uniformly over [0,1.6]. Update after each observation with the packet prediction error and known noise covariance. The posterior mass on the variable-drag component scores suspected mismatch. Evaluate discrimination against the stable case by pooled AUROC. It is a model-dependent score, not a probability that the true law is novel. Track posterior mean displacement error across the seven ordinary commands before and after the hypothetical measurement on all starts. This diagnostic uses counterfactual outcomes for scoring only.

Compare analytical Bayes, the learned response without the embedding loss and the JEPA-style response, each with fixed or adaptive drag. Fixed-drag filters still update mass and friction. Include fixed-drag analytical Bayes with the prior mass and friction box from amendment 13 to isolate range at equal count. All use the same scrambled 512 hypothesis locations in normalized mass and friction coordinates, 64 prospective draws, and the same 28 unordered suffixes. Use the same numerical likelihood, ties and action enumeration. Predict before buying. Buy only if expected success gain exceeds the price. All response tables are precomputed. Equal online planning counts do not equalize offline training or encode equal physical assumptions. On the first 12 pairs and four draws also use 1,024 hypotheses and 128 samples together. No tuning on outcomes.

## Evidence required before a walking extension

Use 5,000 paired crossed resamples of physical pairs and fits, preserving the pairing of laws and all within-pair draws. Intervals are descriptive 95 percent percentiles. Require at least one net point and a positive lower bound on both unfamiliar laws over adaptive analytical Bayes, the no-embedding model, the fixed-drag counterpart and the two constant pulse choices. Also require a positive lower bound for use of the optional sensor on selected actions and the purchase contrast with analytical continuations held fixed, and a positive gap against adaptive Bayes on both numerical subsets. Report all failures. For attribution also cross the two controllers in both orders as in amendment 13. Stop for review after development. No hardware, confirmatory evaluation, new primary or external registration.
