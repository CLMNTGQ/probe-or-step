# JEPA and contact memory · Research plan

Simulation development proposal, 12 December 2026. Starting point [ae2f6d6](https://github.com/CLMNTGQ/probe-or-step/tree/ae2f6d6cc198b17492f77cf5393d7bb77ad19d06). This proposal introduces no new experiment or change to the confirmatory protocol.

## What would distinguish the approaches?

Given comparable current observations, prices and deadlines, can the order of past contacts predict whether waiting will eliminate a chance to correct a movement in a new situation? If so, can latent rollouts use this memory better than a direct recurrent policy or a dynamic physical filter?

Three capabilities matter. A history may help identify a constant parameter. A material may retain an internal state that depends on previous loading. Finally, a planner may use that state to decide when to measure. Demonstrating the first capability leaves the other two unproven.

## Starting point verified in the repository

- [ContactPredictor](https://github.com/CLMNTGQ/probe-or-step/blob/ae2f6d6cc198b17492f77cf5393d7bb77ad19d06/experiments/contact_jepa/network.py) encodes one packet and predicts ten continuations in parallel, with three residual pose targets at 1.10, 1.60 and 2.20 s. An auxiliary prediction across windows contributes during training. The predictor alone does not propagate a recurrent belief through a sequence of commands.
- [Continuous collection](https://github.com/CLMNTGQ/probe-or-step/blob/ae2f6d6cc198b17492f77cf5393d7bb77ad19d06/experiments/contact_jepa/collect_stream.py) already includes sequences and regime changes. It executes one continuation per observation. These development data support a memory diagnostic. They lack the two counterfactual outcomes required to assess the purchase.
- The [latest feasibility check](https://github.com/CLMNTGQ/probe-or-step/blob/ae2f6d6cc198b17492f77cf5393d7bb77ad19d06/revision/PREFIX.md) found an advantage of 0.18 points over distance for walking and a tie with the filter for pushing. The decision representation compresses the first 100 milliseconds into one bit. Test the order of samples within one contact separately from the sequence of multiple contacts.

## Stage 0 · Audit existing data before collecting more

1. Check the availability of training streams and the exclusions in [SEEDS.md](SEEDS.md). Treat previous validation results as exposed data. Preserve the transfer protocol’s reserved data. Record new development choices before running calculations.
2. On development data alone, compare four inputs using the same lightweight predictor. Try the latest state, the continuous RMS summary, the ordered samples of the current contact, then several contacts and commands. Use only signals available before the choice. Exclude the rest of the paid window. Never concatenate independent starts to simulate a history.
3. Establish what each archive can identify. On streams with a single action, predict the observed response to exactly the same command across methods. Compare errors in pose and contact response on disjoint trajectories. Include a simple model of the current state and delays as a control. The benefit of purchasing remains unidentified at this stage.
4. If data are missing, record the protocol and collect only the missing fields on development runs. Log command times and when each sensor reading becomes available. Estimate the cost per trajectory before a long run.

**Deliverable.** Make a table of fields, access times and feasible comparisons. A null result on the memoryless simulator is a valid control.

## Stage 1 · Build a causal test of memory

Start with pushing. Introduce a single mechanism with an internal state, such as residual elastic displacement at contact that relaxes over time. Then test a deformable support on MicroDuck that recovers between two footfalls on the same area. Justify the physical model and parameters with primary sources or explicitly label them as synthetic. Changing a solver setting does not establish a measured material property.

| Paired trajectories | What the pair tests |
| --- | --- |
| Same visible state, different loading histories, different future responses | The history may contain information missing from the current observation. |
| Same past, with the internal state restored to equilibrium in one copy | Does the added mechanism cause the effect? |
| Different histories followed by enough rest to return to equilibrium | Does the effect disappear as expected? |
| Same internal state and sensor, different correction deadlines | Does the value of information depend on which actions remain possible? |

Match position, velocity, actuator state, queued commands and remaining time. Measure residual discrepancies. Restore simulator variables in a physically consistent way. Reserve artificial resets for diagnostics. Measure primary performance on feasible trajectories without teleportation. Give all baselines access to past actions and loads.

Restore each start with matched noise. Replay three options. The robot can buy the measurement now, wait for the same timestamped data or never receive them. Fix the common continuation policy. For the first comparison, retain the previous bench’s price of 0.05, three commands, deadlines and permitted corrections. Check that the measurement can still add information after the free history.

**Decision.** Check the protocol’s discrimination criteria, cases where the preferred decision reverses at the same price and the margin over the strongest simple baselines. Retain the development threshold of one net point, a positive descriptive lower bound on both tasks and an advantage over direct prediction. If these conditions fail, explain and publish the limitation before expensive training.

## Stage 2 · Candidate architecture if the margin exists

1. Add recurrent memory of commands and contacts to the shared encoder. One branch tracks fast motion and another retains the contact response. Compare with a single GRU of matching capacity. Keep internal simulator state out of deployment inputs.
2. From the same state, sample two feasible command sequences that differ at just one step. Train the model to predict future representations and, in an ablation, the difference between branches. Give both branches the same targets and normalization. Avoid normalization specific to an unseen action identifier. Check latent variance, effective rank and sensitivity to shuffling commands.
3. Test a deterministic predictor first. Introduce several persistent hypotheses only if incompatible responses remain possible given the available history. Check calibration with a probabilistic score and measure net success. Keep hypotheses consistent across steps.
4. Simulate immediate and delayed delivery with matched noise. Before disclosure, hypotheses that generate indistinguishable histories must share actions. The target encoder sees future windows only during training.
5. To isolate the contribution of simulation, use a shared encoder to compare a direct head with rollouts over 1, 2 and 3 commands. Also train a separate direct GRU. Give the dynamic filter the same history and fit its parameters on development data only. Keep the remaining baselines from the roadmap and common limits on data, labels, latency and computation.

## Stage 3 · Evidence and scope

- Reserve families of loads, rest periods and command sequences. Split the data before generating windows. Keep both members of a pair and every branch from the same start in one split.
- Report the net value of purchasing under the same downstream controller. Separate the benefit of memory, the benefit of simulation and the advantage over a physical model. Better reconstruction alone establishes none of these.
- If the effect persists unchanged after controlled removal of physical memory, look for a shortcut. If the GRU matches performance, prefer it under compute constraints. If the dynamic filter wins, document its calibration cost and range of validity.
- Before any test, submit a single primary comparison for human review, recalculate joint power and account for families, starts and seeds. This exploration does not automatically authorize a protocol freeze.

## Focused reading and limits on novelty

The original review consulted abstracts and used indexed arXiv abstracts for PAST-WM and Tactile-JEPA. These preprints do not establish priority for the proposed idea.

- Danny Tran and Kristen Grauman (2026), [Learning Persistent-State World Models from Video](https://arxiv.org/abs/2612.06840). Prior work has studied persistent action-conditioned memory. This proposal asks whether a correction becomes unavailable during a delay.
- Santosh Kumar Radha and Oktay Goktas (2026), [UWM-JEPA: Predictive World Models That Imagine in Belief Space](https://arxiv.org/abs/2605.25313). Examine how to retain multiple futures and use counterfactual targets. Their hidden-velocity task leaves the benefit for our robot open.
- Elizaveta Kovtun, Matvey Konovalov, Andrey Sakhovskiy and Semen Budennyy (2026), [Tactile-JEPA: Topology-Aware Self-Supervised Representation Learning for Distributed Tactile Sensors](https://arxiv.org/abs/2609.24385). Test masking by joint group only if separate signals are recorded. Tactile skin and proprioception are different modalities.
- Lucas Maes, Quentin Le Lidec, Damien Scieur, Yann LeCun and Randall Balestriero (2026), [LeWorldModel: Stable End-to-End Joint-Embedding Predictive Architecture from Pixels](https://arxiv.org/abs/2603.19312). Compare this alternative stabilization method separately on the same data.
- Randall Balestriero and Yann LeCun (2025), [LeJEPA: Provable and Scalable Self-Supervised Learning Without the Heuristics](https://arxiv.org/abs/2511.08544). SIGReg provides a regularization control. This technique alone establishes neither physical memory nor decision value.
