# What survives the pivot in the frozen RSSM?

A post-pivot diagnostic on the 2.2 s schedule, with the original RSSM checkpoint and the C/D continuation pair identified in the earlier evaluation. Fit a separate standardized logistic support classifier (C=1) and a two-output linear ridge success readout (alpha=10) on 32 original training starts, then evaluate once on 32 fresh paired starts (5000–5031). The ridge receives binary paired success targets during fitting; it never receives support labels. Ties choose C. Its scores are for ranking, not calibrated probabilities. Training and evaluation cover the same two simulated surfaces and one target. The test focuses on the previously identified failure, not all actions or first-action selection.

| Representation | Support identification | C/D selected successes |
|---|---:|---:|
| Before movement, proprioceptive summary | 32/64 | 44/64 |
| After pivot, raw proprioceptive summary | 61/64 | 60/64 |
| After pivot, frozen posterior probabilities | 64/64 | 63/64 |
| After pivot, mean sampled recurrent state | 63/64 | 62/64 |

The native terminal imagination and success head obtained 44/64, including 12/32 on the soft support. Ridge on the frozen posterior chose C on all firm starts (32/32) and D on all soft starts (31/32). The observations suffice to distinguish these two simulated supports. The native transition, sampling scheme and terminal readout remain possible sources of ranking error. The supervised diagnostic is neither a pre-action planner nor a demonstration of self-supervised planning.

Each posterior feature averages the categorical probabilities over 24 initial-state particles. The sampled-state diagnostic averages the 24 sampled fork states instead. The native score uses 24 terminal draws for each of the 24 particles. All paired comparisons share initial-state random numbers, both supports and both fixed-action outcomes.

## Replay

Follow the world-model V1 environment setup, including both PyTorch and MuJoCo, and install scikit-learn (used here: 1.8.0). Run from the repository root with the archived training starts in /tmp/duck-sequences.

```sh
python experiments/world_model/diagnose.py collect --rl /tmp/probe-microduck-rl --walk /tmp/probe-walk.onnx --fresh /tmp/duck-fresh
OPENBLAS_NUM_THREADS=1 python experiments/world_model/diagnose.py evaluate --train /tmp/duck-sequences --fresh /tmp/duck-fresh --weights research/world-model-v1/rssm.pt --output /tmp/episodes.csv
```

[Per-start diagnostic scores and paired outcomes](episodes.csv)

## Next experiment

1. Train a sequence encoder on windows of time-ordered gyro and joint measurements. Condition a predictor on the requested command and duration. Predict the future window's embedding from past embeddings, using a moving-average target encoder and an explicit variance or covariance constraint. Reserve support, task success and simulator pose for downstream evaluation. Check latent variance and action-shuffle degradation before interpreting downstream scores.
2. Freeze the encoder and predictor. Fit a small goal-conditioned outcome head on separate labeled development episodes. For each candidate move, forecast the intermediate state, compare admissible continuations and log the pre-action probabilities. Compare a deterministic latent forecast with multiple plausible futures when ambiguity could change the continuation.
3. At equal data and action budgets, compare against the Bayesian selector, the original RSSM, the same-capacity observation-prediction model and the direct frozen-feature readout. Evaluate on new paired seeds and held-out dynamics, with perturbations separately affecting nuisance sensors and task-relevant contact. Report terminal success, paired decision regret against the best fixed first branch per prespecified condition, forecast error, falls and planning latency. Fix the test distribution and policies before evaluating.
4. Use the existing hardware pilot to measure sensor timing, resets and noise. Evaluate offline first. For physical execution, expose only validated motion primitives, independent stop and onboard limits. Transfer evidence requires new measured episodes across sessions.
