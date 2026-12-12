# Updating memory and buying information

See the [initial protocol](protocol.md) and [paper, section 14](../../paper/main.pdf). The gate exchange, independent-reset intervention and comparison of interpolation rules are exploratory. Each confidence interval is a paired percentile bootstrap over independent draws, conditional on fitted parameters. No multiplicity adjustment. All work here is simulated.

## What changed

* Pushing. A hidden dry replacement increased the learned update weight from 0.408 to 0.594 on matched replay. In closed loop the late gain over slow averaging was 0.208 [0.163, 0.255], versus 0.001 [−0.022, 0.024] on stable objects. The gate exchange preserves the set of instantaneous weights within the swapped arm, coupling pairs for resampling. Neither forecast selected a dedicated pulse for the adaptive model. The first-action forecast uses simulator samples and the learned controller. The first measurement mask preserves displacement.
* Walking. A high update weight persisted even on stable contacts. To suppress reset-specific information we drew the target rollout independently at the same support. In a separate cohort, changing-route error fell from 10.47 to 3.20 cm for adaptive memory and from 10.19 to 3.02 cm for latest. This uses support identity for pairing at training time. The 4 cm/10 degree diagnostic yielded 56 versus 57 hits respectively for the two independent-target models. Under the original tolerance the counts were 91 and 88. Each denominator is 96 checkpoints in 24 trajectories. These experiments hold the walking start fixed. They cannot establish an advantage of testing.
* Delayed release. Conditional outcome tables learn from simulated command hits. At 8 s, exponential interpolation selected the analytic decision in six of six settings. Linear interpolation selected five. Retention and cue quality are given. Only first-release utility is measured. The diagnostic channel is designed into the task. This is a controlled positive result for the decision rule.

## Reproduction

Use the [pushing environment](../sequential-pushing/README.md) and [robot setup](../sequential-microduck/README.md). FIT points to isolated schedules for 20000–20023, RL to the pinned robot source and WALK to the ONNX checkpoint. Keep the robot packages and BAM on the Python path. Run from repository root with a fresh temporary directory.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH="$PWD/experiments/sequential_pushing:$PWD/experiments/sequential_microduck:$PWD/experiments/adaptation_sweep:${PYTHONPATH:-}"
code=experiments/two_timescale
out=$(mktemp -d)
mkdir "$out/a" "$out/b"
python "$code/push.py" > "$out/push.json"
python "$code/delay.py" > "$out/delay.json"
python "$code/duck.py" fit "$FIT" "$out/same.pt"
python "$code/duck.py" independent "$FIT" "$out/cross.pt"
python "$code/duck.py" "$out/same.pt" "$RL" "$WALK" "$out/a" 0 1
python "$code/duck.py" "$out/cross.pt" "$RL" "$WALK" "$out/b" 0 1 "$out/same.pt"
python "$code/aggregate.py" "$out/a" 29000 > "$out/duck.json"
python "$code/aggregate.py" "$out/b" 30000 > "$out/independent.json"
python "$code/check.py" "$out"
python "$code/figure.py" "$out"
```

The archived runs used six workers (replace 0 1 by each shard index 0 through 5 followed by 6). Use only locally generated checkpoints. The JSON files include all robot episode records, pushing summaries with first-action forecasts indexed by fit, mask, route and command, and delayed summary vectors ordered selected minus skip, selected minus test, selected, test, skip. The prior error in push.json starts at slot two. Replay uses random nonzero ordinary pulses. The forecaster draws from the training mixture without seeing the evaluation condition. Drag coincides with resampling the object, so differences from stable contact include both changes.
