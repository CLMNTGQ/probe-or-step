# The decision value of an exploratory step

Research note 01 · 10 December 2026

**Claim to test.** Before a biped moves, an action-conditioned world model can estimate how much a diagnostic movement changes its probability of reaching a goal on time relative to immediate, adaptive motion. The proposed contribution is a prospective calibration test of that estimate under changes in goal tolerance, together with a physical control for the informational contribution of sensor history. These are hypotheses. The result below comes from an exactly solvable decision problem.

## Closest precedents

| Work | What is estimated or used to choose an action | Evaluation reported | Consequence for our design |
|---|---|---|---|
| [Klenske & Hennig, JMLR 2016](https://jmlr.org/papers/v17/15-162.html) | Expected future learning in approximate Bayesian dual control | Simulated control under uncertainty | Immediate movement can teach the controller. Give direct execution its own observation update. |
| [Liang et al., RSS 2020](https://roboticsproceedings.org/rss16/p085.pdf) | Exploration tailored to parameters relevant to task execution | LQR, real pouring and dragging | Compare against task-oriented exploration and classical identification. |
| [Aoyama et al., CoRL 2025](https://proceedings.mlr.press/v305/aoyama25a.html) | Sensitivity of a privileged policy to property errors and an uncertainty-based stopping rule | Striking success and exploration time, including physical evaluation | Closest method comparator. Adapt the stopping rule using development data and disclose supervision differences. |
| [Sobanbabu et al., CoRL 2025](https://proceedings.mlr.press/v305/sobanbabu25a.html) | Informativeness of commands for identifying physical parameters | Identification and legged sim-to-real task performance | Include a baseline that acquires information about dynamics. Its preferred action can depend differently on goal tolerance. |
| [Fujii & Murata](https://arxiv.org/abs/2512.01924) | Goal-directed and exploratory behavior under a hierarchical world model | Real robotic manipulation | Switching between exploration and execution already has a physical precedent. Evaluate the magnitude and calibration of the forecast gain. |
| [Duan et al., WorldOracle](https://arxiv.org/abs/2610.18826) | Action-conditioned model predictions | Paired real executions for manipulation | Repeated real branches can score predictions. For our question, downstream actions must also depend on observations. |

The distinction to defend against Poke and Strike is the **prospective, signed forecast of improvement over an adaptive direct branch**, verified with independent physical repeats across goals. This is a targeted comparison of six sources. Before a priority claim, extend it to value-of-information estimation, policy-value calibration and belief-space planning, and inspect comparator implementations for exactly which feedback their direct-execution arms receive.

## What the robot knows at each decision

| Stage | Direct | Probe, rich feedback | Probe, reduced feedback |
|---|---|---|---|
| Before motion | Same goal, deadline, prior sensor history and candidate first movements. Predict both branch values and log them before random assignment. | Same | Same |
| First interval | Start the task and observe ordinary motion. | Execute the fixed diagnostic primitive and record its full response. | Execute the identical primitive. |
| Continuation choice | Use current pose, clock and direct-motion history. | Use current pose, clock and transient probe history. | Use the same pose estimator and clock. Hide the transient history from the continuation, including cached hidden states. |
| After the choice | All policies receive the ordinary feedback stream, with the same remaining action menu and compute limit. Score success with independent pose measurements. | Same | Same |

Let V be the probability of arriving and dwelling within goal tolerance before the common deadline. Specify the branch and continuation policy when estimating V. The net value is Δ = V(probe-rich) − V(direct); the incremental value of the transient signal is I = V(probe-rich) − V(probe-reduced). Pose can convey information about the backing in every branch. I concerns the additional history available at the continuation decision. Estimates are averages over repeated assignments within comparable starts. An individual physical run only reveals its assigned outcome.

## Exact reference experiment

Two equally likely hidden regimes require different continuation commands. Each first movement produces a binary signal about the regime with accuracy q ≥ 0.5. After observing the signal, the controller chooses a continuation. A matching command succeeds with probability 1, and a mismatched command succeeds with probability t. Increasing t models a more forgiving goal; it is a dimensionless proxy that has yet to be mapped to a MicroDuck pose tolerance. Each branch independently retains sufficient time with probability s. The direct branch has s = 1 in this example. There is no mechanical benefit from the probe in this toy problem.

The program sums the joint success probabilities over hidden regimes **before** maximizing over continuations for each observable signal. For the symmetric prior this gives V = s [ t + (1 − t) q ]. For a hidden signal after the same probe, use q = 0.5. The code also accepts asymmetric priors, for which the simple symmetric expression generally does not hold.

![Exact net gain over an adaptive direct movement for three levels of ordinary-motion information](figures/exact-probe.svg)

*Figure 1. Exact enumeration. Probe signal accuracy and deadline survival are both 85%. Each line gives the value of the probe relative to ordinary motion of a different signal accuracy. Zero is indifference.*

With 65% direct reliability, strict goals give V(probe) = 72.25% and V(direct) = 65%. The probe gains 7.25 percentage points. At t = 0.5 it loses 3.875 points. The decision changes at t = 29/89, about 0.326. At t = 0, the value of the extra signal relative to a blind continuation after the same probe is 29.75 points. This difference from 7.25 points is why both physical contrasts matter. With 75% direct reliability the probe loses even under the strictest goal. The values illustrate an experimental design; they estimate no robot parameter.

**Reproduction.** With Python 3 and Matplotlib (verified with 3.10.8), run `python experiments/exact_probe.py` from the repository root. The script checks the enumeration against the independent expression on 96 parameter combinations, exercises the example in the roadmap and asymmetric priors, then writes Figure 1. [Reference implementation](../experiments/exact_probe.py)

## Decision before hardware scaling

The [pilot protocol](pilot-protocol.md) specifies how to test the physical prerequisites. A useful negative result would be that direct movement reliably identifies the regime before the choice matters. Freeze the primary comparison and estimate test precision from independent physical episodes before treating any observed threshold as a robot result.
