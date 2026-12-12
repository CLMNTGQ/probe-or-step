# Neural joint-embedding prediction for MicroDuck

[Protocol](protocol.md) · [Architecture](architecture.pdf) · [Results figure](comparison.pdf) · [Paper §16](../../paper/main.pdf) · [Code](../../experiments/contact_jepa)

The model learns to predict residual motion from contact. On 24 new paired resets, forecasting the diagnostic roll's signal changed 99 of 1,152 gesture-family choices across three fits. Utility increased by 0.0027 per block with a paired 95% interval of [−0.0114, 0.0154]. Replacing nearest-grid planning with simplex interpolation reduced the count to six on the corresponding live runs. The evidence supports sensitivity to actions and observations. It leaves the benefit of selective testing unresolved.

## Training and deployment

The 35 inputs are four pose features and 31 log RMS motion features. The task is proprioceptive and uses simulated localization. A 16-dimensional pose code and a 16-dimensional sensor code combine with gesture identity to form a 32-dimensional context. The predictor uses this context and one of ten candidate action IDs to output three 16-dimensional embeddings. Training targets are mean pose, including uprightness, over ticks 46–55, 71–80 and 101–110. The prefix stops at tick 15 or 25. Fit-only normalization removes the mean and scales by standard deviation for each gesture, action and target window. We use 12 resets for fitting, four paired support forks per reset. No support ID enters the neural loss or clustering. All paired continuation outcomes are available during training.

The detached target encoder tracks the online pose encoder with decay 0.99. The shared online encoder also maps intermediate future poses during training for a next-window prediction task. In addition to primary mean squared embedding error, the loss adds 0.3 times this auxiliary error, 0.5 times a standard-deviation floor penalty at 0.7 and 0.015 times the off-diagonal covariance penalty. Training uses 120 epochs of AdamW, learning rate 0.002, gradient norm clipping at 5 and batches of 64 packets. The three seeds are 11, 29 and 47. See [training](training.json) and the [fixed-target control](fixed-training.json).

At inference no future pose is available. The ten predicted continuations for the current gesture are compared against the corresponding slices of four prototypes. A second set of 12 resets estimates signal frequencies conditional on prototype. Rewards use both sets of resets. The planner retains the [active route](../active-route/README.md) dynamics and cost. Neural prediction reaches the window ending at 2.2 s from the start of the current block. The six-block horizon belongs to the discrete belief planner. This is a compact JEPA-style implementation informed by [I-JEPA](https://arxiv.org/abs/2301.08243) and [V-JEPA 2](https://arxiv.org/abs/2506.09985). It uses no pretrained image or video weights.

## Reading the evidence

* [Diagnostics](diagnostics.json) cover isolated starts 22000–22063. A ridge probe fitted on calibration predictions decodes position and is never used in control. Wrong-action and wrong-contact comparisons exchange predictions across action indices and across supports at fixed reset respectively. Latent loss depends on the target space. Compare physical readouts across models instead.
* [Paired results](results.json) and [records](routes.json.gz) include 264 primary runs, 48 original-reset runs and 48 interpolation runs for seed 11. The fresh sample uses 32000–32023 with support schedules 31000–31023. The original cohort reuses 31000–31023 and the previous archive. Confidence intervals resample paired resets within schedule strata 5,000 times, after averaging over training fits. An extra roll is a full-roll versus blind-walk disagreement at one shared prior, distinct from subtracting independently visited roll counts.
* [Numerical sensitivity](sensitivity.json) completes the live interpolation comparison with [96 runs](extra-smooth.json.gz) for seeds 29 and 47. [Controls](controls.json) include interpolation on recorded priors and [72 runs](fixed.json.gz) with a frozen random target of identical width. Exploratory analyses reuse the same resets.
* [Event audit](audit.json) and [replays](replays.json.gz) cover 99 additional rolls. Each has a walk replacement and an erased-update intervention, followed by full replanning for up to six blocks. Every prefix was checked before saving. One immediate continuation changed and 70 trajectories first diverged later. For 28, no command changed in the available window. Intervals average selected events and fits within reset before bootstrap resampling. They describe a policy-selected subset. No physical robot was tested.

## Reproduction

Use the [robot setup](../sequential-microduck/README.md) and its four isolated schedules. FIT and TEST should contain the four subdirectories 15/50, 15/60, 25/50 and 25/60 with resets 20000–20023 and 22000–22063 respectively. RL points to the pinned robot source and WALK to the ONNX checkpoint. Keep the simulator packages and BAM on the Python path. Runs used Python 3.12.16, CPU PyTorch 2.15.0, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0, MuJoCo 3.10.0, ONNX Runtime 1.23.2 and Matplotlib 3.10.8.

From the repository root, verify the saved weights and decisions even without running new missions. Pass FIT as the optional third argument to check.py to retrain and compare fit 11.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH="$PWD/experiments/active_route:$PWD/experiments/sequential_microduck:$PWD/experiments/adaptation_sweep:${PYTHONPATH:-}"
code=experiments/contact_jepa
old=research/active-route/routes.json.gz
python "$code/check.py" research/contact-jepa "$old"
```

For a complete rerun, use the same environment. The two final numbers in the simulator commands are shard index and shard count. We used eight workers per batch. Complete each batch before starting another. Use a fresh raw directory. The optional replay flag --resume applies only to interrupted runs of exactly the same configuration.

```sh
set -e
out=$(mktemp -d)
raw=$(mktemp -d)
w="$out/weights"
python "$code/train.py" "$FIT" "$w" jepa direct
python "$code/train.py" "$FIT" "$w" fixed
cp "$w/"*training.json "$out/"
python "$code/diagnostics.py" "$FIT" "$TEST" "$w" "$out"
for m in references jepa direct original smooth fixed sensitivity; do
    python "$code/simulate.py" "$m" "$FIT" "$w" "$RL" "$WALK" "$raw" 0 1
done
python "$code/evaluate.py" "$raw" "$out" "$old"
python "$code/replay.py" "$w" "$RL" "$WALK" "$raw" 0 1
python "$code/evaluate.py" "$raw" "$out" "$old" audit
python "$code/controls.py" "$raw" "$w" "$out"
python "$code/sensitivity.py" "$raw" "$out"
python "$code/figures.py" "$out"
python "$code/check.py" "$out" "$old" "$FIT"
```
