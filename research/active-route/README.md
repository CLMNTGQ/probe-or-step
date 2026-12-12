# Does a controller roll to learn or to move?

[Protocol](protocol.md) · [Manuscript §15](../../paper/main.pdf) · [Figure](route.pdf) · [Paired results](summary.json) · [Replay audit](audit.json)

The full labelled planner outperformed each fixed gesture family. Forecasting the extra observation from rolling did not improve utility on this route. Ordinary walking already provided a strong signal in isolated calibration. The latent model sometimes rolled for predicted information, but deleting the resulting measurement never changed the immediate continuation on those 15 occasions.

## Design

All 24 starts run each policy for 16 × 2.2 s with 50 Hz policy updates, four 5 ms MuJoCo substeps per update. All actions keep the same clock. The local command list repeats after eight blocks. The plane changes parameters in time, so this is not a spatial terrain-crossing benchmark. In the changing strata the two boundaries fall at zero-based indices 4–6 and 10–12. They are hidden from the controller. No camera, no hardware and no claim that hidden support can be inferred visually.

The four candidate first gestures are forward and roll at 15 ticks, then forward and roll at 25 ticks. Each opens ten continuation choices. Each controller has access to local pose and a log RMS packet from the last 20 available ticks of gyro and joint data. We score maximum position and absolute yaw error separately over the final ten ticks. The score is a negative loss, higher is better. Secondary hits use 8 cm and 20 degrees. The 0.03 roll penalty is a modelling choice, not a measured energy cost.

The primary world model uses training support labels, a discriminant observation model, a confusion matrix with 0.25 added to every cell, and expected rewards from simulator forks. Belief persistence is assumed. The value function plans over beliefs and known future goals, with no neural prediction of future body state. Both arms execute with full observation access. The blind intervention changes only the imagined roll channel. The walk and roll controls constrain only the current gesture family at each decision, retaining the unrestricted future value function. The uncertainty rule rolls below 0.7 maximum prior mass. The privileged comparator uses the nearest calibration support in normalized parameter space. It is not an upper bound. Latest resets to a uniform prior and uses one-block planning. Compare myopic with latest to isolate history.

The prospective protocol covers the eight labelled arms. The latent reader, replays and interpolation checks are exploratory and reuse the same starts. The latent variant learns eight principal components of action-conditioned endpoint banks from 48 forks of initial states (12 resets × 4 supports), fits four clusters, and predicts embeddings by ridge regression. Another 48 states calibrate the channel. Training uses paired simulator interventions without numerical support labels. This is a linear predictive representation, not a neural JEPA or RSSM. Parameters are fitted once. The confidence intervals condition on this fit.

## How to read the archive

* [routes.json.gz](routes.json.gz) has the 24 schedules and 288 runs in seed order, each with 16 decisions, priors, observations, forecast vectors, commands and scores. These are decision records, not full simulator state dumps. In summary.json, vs_arm is the full model of the same family minus that arm. Each triple is estimate, lower and upper paired bootstrap limit. The uncertainty and fixed-gesture comparisons use the labelled model only.
* [forks.json.gz](forks.json.gz) has the 30 replay suffixes keyed by seed, zero-based block and intervention. Prefix equality is checked on replay. The walk branch takes the blind forecast's preferred walk once. Erase keeps the roll and uses the prior as the posterior once. Subsequent choices are unrestricted. Replays use the same simulator reset and sum utility over at most six blocks. The audit averages events within each of 12 selected starts before resampling. Selected events are not independent.
* [resolution.json](resolution.json) identifies extra rolls on the same recorded priors at grid denominators 12, 24 and 36. [smooth.json.gz](smooth.json.gz) contains another 48 live runs using barycentric interpolation. [smooth.json](smooth.json) reports paired results. No variant provides a statistically resolved positive forecast benefit.

## Reproduce

Use the [pinned robot setup and isolated schedules](../sequential-microduck/README.md), with FIT, RL and WALK as defined there. Keep BAM and the robot environment on the Python path. Run from repository root.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONPATH="$PWD/experiments/sequential_microduck:$PWD/experiments/adaptation_sweep:${PYTHONPATH:-}"
code=experiments/active_route
raw=$(mktemp -d)
out=$(mktemp -d)
for script in route latent forks interpolate; do
    python "$code/$script.py" "$FIT" "$RL" "$WALK" "$raw" 0 1
done
python "$code/report.py" "$raw" "$out"
python "$code/audit.py" "$raw" "$out"
python "$code/resolution.py" "$FIT" "$out"
python "$code/smooth_report.py" "$raw" "$out"
python "$code/plot.py" "$out"
```

The archive used eight shards per simulation script, replacing 0 1 by each index 0 through 7 followed by 8. Finish all latent shards before replay. The bootstrap uses 5,000 draws over starts within the three schedule strata for route scores. No correction for exploratory comparisons.
