# Does an early measurement still matter at 16 seconds?

The experiments separate cumulative benefit from storing interaction history, using one specific transient, and deliberately acquiring it. All data here are simulated. The main track is one-dimensional and assumes full settling before another force pulse. It tests repeated positioning and braking. The delayed-release task is a constructed positive control. The [continuous biped pilot](../sequential-microduck/README.md) uses a second simulator and a distinct controller.

[Horizon figure](horizons.pdf)

| Question | Paired result at 16 s |
|---|---|
| Is a measurement valuable when use is delayed? | For the designed binary release at 12 s, the probe gains 0.284 with persistent mass and loses 0.058 under a 50% retention probability per interval. |
| Is the full history useful in pushing? | A recurrent predictor gains 0.308 utility over a matched latest-transition predictor with unseen drag. The episode interval is 0.249 to 0.368, conditional on three fits. |
| Did the learned controller deliberately choose the diagnostic pulse? | Zero out of nine fit/route combinations. Its matched hybrid planner changed between ordinary actions in two cases. |
| Does analytical decoding account for the transfer gain? | Matched bilinear and analytical models on 25 contexts have differences close to zero in both contact families. The four-prototype baseline fares worse. |

## Design and archives

- [Delayed test](delayed-protocol.md) and [18 conditions](delayed-results.json). The same 4,096 random draws are reused across conditions. A test sign is correct with probability 0.90 and costs 0.12. Later travel is measured with 12 mm noise. One successful placement earns one unit.
- [Sequential pushing](protocol.md) and [paired results](push-results.json). Training uses 384 repeated interaction tables, clustered by sensor response. A successful dock earns one point and applied work costs 0.05 points/J. Dock scores are cumulative and sampled at 4, 8, 12 and 16 s. The controller informed of physical parameters uses the same local optimizer and is a reference with imperfect planning.
- [Continuous transfer](transfer-protocol.md) and [results](transfer-results.json), followed by [matched controls](grid-protocol.md) and [results](grid-results.json). Each test uses new 512-episode draws. In the grid results each triple contains the full-horizon action, the first-dock action and the masked-forecast action.
- [Recurrent ablation](recurrent-protocol.md) and [per-fit results](recurrent-results.json). The one-step and recurrent predictors receive the same action, displacement, acceleration and missing-trace flag. Both receive paired counterfactual displacement and mechanical work targets for each command during training. Three fits are averaged within episode.
- [Hybrid first decision](choice-protocol.md) and [results](choice-results.json). Choices are ordered by fit then goal. Each row gives the 16 s action, masked-forecast action, ordinary action, and 4 s action. Action 7 is the diagnostic pulse. The controller predicts responses locally while the outer simulation uses interaction tables sampled from the calibration range.

All intervals are pointwise paired bootstrap intervals over episodes. Differences in utility are in units of dock reward after work costs. Simulated trajectories are deterministic given context and commands. Independent measurement noise is shared across paired interventions. Latest-only filtering retains position from odometry. The trace intervention keeps the measured displacement. Once actions diverge, later physical observations may differ.

## Reproduce from repository root

Use Python 3.12 with NumPy, SciPy, scikit-learn, Matplotlib and CPU PyTorch. The recurrent runs used PyTorch 2.15.0+cpu. The scripts use fixed seeds.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
code=experiments/sequential_pushing
out=research/sequential-pushing
python "$code/check.py"
python "$code/experiment.py" --output "$out/push-results.json"
python "$code/transfer.py" --output "$out/transfer-results.json"
python "$code/grid.py" > "$out/grid-results.json"
python "$code/delayed.py" > "$out/delayed-results.json"
python "$code/recurrent.py" > "$out/recurrent-results.json"
python "$code/choice.py" > "$out/choice-results.json"
python "$code/figure.py" "$out" "$out/horizons.pdf"
```
