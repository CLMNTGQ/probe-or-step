# MicroDuck simulation and Bayesian reference

**Scope.** These are exploratory CPU MuJoCo measurements using the Pollen robot and a released walking policy. The two floor responses, command menu and deadlines are experimental choices. All hardware trials remain pending.

## Result on held-out starts

| First movement | Pre-action predicted success | Held-out successes | With an unconditioned continuation |
|---|---:|---:|---:|
| Direct forward motion | 98.48% | 128/128 (100%) | 128/128 |
| Exploratory left pivot | 66.64% | 87/128 (67.97%) | 68/128 |

Primary goal: (15 cm, 4 cm, 25°), with tolerances 4 cm and 10°. The forecast probe-minus-direct difference was −31.85 percentage points. The held-out paired estimate was −32.03 points (95% paired seed-bootstrap interval −39.84 to −24.22). The interval conditions on the fitted controller and this simulator. Selecting the probe continuation with feedback recovered 19 successes relative to its best training-selected fixed continuation. Direct motion already identified the support in 127 of 128 trials; it achieved the same success count with a fixed continuation. The probe identified 128 of 128. Neither diagnostic measures the isolated value of the transient given a matched post-movement pose; that additional control remains a separate experiment.

![Measured gain across goal tolerances](paired-gains.svg)

Across two target poses and 16 tolerance pairs each, 29 comparisons favored direct execution and three were ties in the empirical success rate. There was no observed positive probe gain. The mean absolute gap between the Bayesian gain forecasts and observed gains over this specific 32-cell grid was 3.57 points. These are correlated re-scorings of the same rollouts. Classification accuracy and agreement on an all-direct decision surface do not demonstrate calibration in a regime where exploration helps.

![Pre-action forecasts and paired held-out gains](forecast-check.svg)

## Robot, pairing and task

- **Sources.** The [runtime and policy-set pin](https://github.com/pollen-robotics/microduck/blob/f18bcba8f70e480a5971aafc93d86e711b28b051/scripts/seed-policies.sh) identifies the released walking model. We use the [CPU rehearsal and MJCF](https://github.com/pollen-robotics/microduck_rl/tree/5cb94acc14fdaeca0e0e2b20e076b18761db0aaf) and [BAM actuator implementation](https://github.com/Rhoban/bam/tree/7aa9bb8c2d6d926fb60972e3de121893a3d7d6ec). The [walking checkpoint](https://huggingface.co/pollen-robotics/microduck-policies/resolve/v10/velstand.onnx) has SHA-256 `ce894d30b3343036d499bfac1102bdaa58d59a21c1b58401ecb70fb6a2f63e0a`.
- **Dynamics.** Ground-contact MJCF; 15 actuators, released 61-input/14-output walking policy, mouth held fixed. BAM M6 uses 5 metal-gear and 10 other joints, 7.4 V nominal, sag gain 0.1, 6 V floor and firmware gain 200. Physics at 200 Hz, control at 50 Hz, seeded delay of 3–6 substeps. Action scale 1.0 follows the exported policy metadata and CPU rehearsal. The full robot daemon, its filters, onboard perception, inference latency and communication are outside this run.
- **Initial conditions.** Perturb the 14 policy joint offsets by independent Gaussian noise (SD 0.007 rad). Settle for 32–53 ticks on the nominal floor. Restore the same in-memory copy of MuJoCo data, BAM torque, command targets, delay queue/RNG, policy memory, damping and friction state before each first action. Both supports start from this same state. At the fork set floor solver time constant to 0.020 or 0.065 s (damping ratio 1, floor priority 2); all other support parameters are shared. This is a solver-level proxy for compliance, including an abrupt onset for the softer surface. Neither constant was identified from material measurements.
- **Primitives.** First interval 0.5 s: forward 0.20 m/s or stationary left-turn command 1.0 rad/s. Then 1.6 s with one of three forward/yaw pairs (0.18, 0.35), (0.23, 0.65), (0.28, 1.0), followed by 0.5 s of zero command. Targets are relative to the pose at the initial fork. Success requires all ten final 50 Hz pose samples inside the positional and angular tolerances, with trunk up-axis projection at least 0.5 throughout the sampled task. No velocity threshold is imposed. Poses are simulator ground truth for scoring and read from last evaluated kinematics (up to 5 ms behind the integrated state). The second target is (18 cm, 8 cm, 43°). The menu and targets were selected following one separate smoke-test seed (999); the held-out comparison is exploratory.
- **Independent units.** 64 training starts (0–63) and 64 held-out starts (1000–1063). Each start branches over both support settings, two first movements and three continuations. This yields 1,536 rollouts, 768 in each partition. Each branch's 128 held-out selected outcomes are clustered into 64 independent seed pairs. Bootstrap both supports and first movements together by seed, 5,000 replicates; intervals are pointwise. Tiny perturbations, ideal sensors and known support classes limit transfer. No runs were dropped.

### Paired protocol and MuJoCo replay

![Paired design from a shared reset to terminal scoring](protocol.svg)

The six fixed-camera MuJoCo frames show the first held-out seed (1000) on the firm support (20 ms). Both branches use the same second command (0.23 m/s forward and 0.65 rad/s yaw). This choice isolates the first command in an illustrative pair.

![Two rows of MicroDuck renders at 0.5, 2.1 and 2.6 seconds](mujoco-replay.jpg)

![Trunk paths on the ground plane, relative to the starting pose](replay-paths.svg)

Dots mark the end of the first motion. Squares mark the deadline. The shaded disk is the primary goal’s 4 cm position tolerance. Heading, dwell and uprightness are scored separately. The replay script checks the ten terminal pose samples of both branches against the saved data. Rendered with unmodified [Pollen Robotics MicroDuck meshes](https://github.com/pollen-robotics/microduck_rl). Rendered panels shared under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

## Bayesian estimator

For each first movement fit a Gaussian likelihood of the four log-RMS sensor features (three trunk gyro axes and norm of policy-joint velocities) conditional on the support. Use an equal prior over the two supports, shrink each covariance 20% toward its diagonal and add a small numerical ridge. Estimate each primitive's on-time success with a Beta(1,1) prior in its training cell. Given early sensor history, select the primitive maximizing posterior-weighted success. The simulator support label is used for training and evaluation. At deployment neither the support label nor future trajectory is supplied to the selector.

Before receiving an observation, integrate that best conditional value over 4,096 draws per support from the fitted emission model. This yields a goal-dependent forecast shared by starts with the same prior. The classifier models support; the payoff table assumes residual sensor variation within a support does not affect the action's success. The reference leaves room for more expressive models to test that assumption. The fixed-continuation comparator simply averages the training action values across supports and takes the best one.

## Reproduce

From the repository root, the scoring and both figures can be reproduced directly from the saved rollouts:

```sh
python -m pip install numpy==2.3.5 scipy==1.17.0 matplotlib==3.10.8
python experiments/microduck/bayes.py research/microduck-sim/rollouts.jsonl.gz research/microduck-sim
```

To regenerate the dynamics on Linux with Python 3.12:

```sh
git clone https://github.com/pollen-robotics/microduck_rl /tmp/probe-microduck-rl
git -C /tmp/probe-microduck-rl checkout 5cb94acc14fdaeca0e0e2b20e076b18761db0aaf
git clone https://github.com/Rhoban/bam /tmp/probe-bam
git -C /tmp/probe-bam checkout 7aa9bb8c2d6d926fb60972e3de121893a3d7d6ec
curl -fL https://huggingface.co/pollen-robotics/microduck-policies/resolve/v10/velstand.onnx -o /tmp/probe-walk.onnx
python -m pip install mujoco==3.10.0 onnxruntime==1.23.2 colorama==0.4.6
export PYTHONPATH="/tmp/probe-bam${PYTHONPATH:+:$PYTHONPATH}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for start in 0 1000; do
  python experiments/microduck/rollouts.py --rl /tmp/probe-microduck-rl --walk /tmp/probe-walk.onnx --start "$start" --count 64 --output "/tmp/probe-$start.jsonl"
done
cat /tmp/probe-0.jsonl /tmp/probe-1000.jsonl | gzip -n -9 > /tmp/probe-rollouts.jsonl.gz
python experiments/microduck/bayes.py /tmp/probe-rollouts.jsonl.gz /tmp/probe-scores
```

The archive contains seed, support, branch, continuation, early features, sampled fall flag and final dwell poses. The compact record supports independent success scoring and other terminal tolerances. Full video and full sensor histories are not part of this archive. Branch restoration was checked by interleaving a different motion before replay at both contact settings. Re-running seed 1001 in a fresh process reproduced all twelve saved records byte for byte.

With the dynamics dependencies and paths above, regenerate the protocol, fixed-camera frames and trajectory diagram using an EGL-capable MuJoCo installation:

```sh
MUJOCO_GL=egl python experiments/microduck/illustrate.py --rl /tmp/probe-microduck-rl --walk /tmp/probe-walk.onnx --output research/microduck-sim
```
