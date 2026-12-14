# When could a measurement change the decision to move?

**Design note, 14 December 2026.** A consequence of the [signed-probe calculation](FORK.md#why-the-bound-holds). This note proposes a check for a future experiment. No new robot observations, change to A1, claim of priority or confirmatory inference.

[Work plan](PLAN_4.md) · [Executable checks](recovery_window.py) · [Previous failure](FORK_TABLES.md)

## A concrete decision

Imagine two equally likely surfaces and a single optional probe that perfectly distinguishes them. The table gives constructed terminal errors in arbitrary units. Success means error at most $r$. The probe costs 0.05. Its motion and signal are identical for every row of the second table.

| Hidden surface | Direct | Probe then plan A | Probe then plan B |
|---|---:|---:|---:|
| 0 | 1 | 1 | 5 |
| 1 | 6 | 5 | 2 |

| Tolerance | Best direct | Best probe, blind, before cost | Best probe with reading, before cost | Preferred action with access | Reason |
|---|---:|---:|---:|---|---|
| 1 | 0.50 | 0.50 | 0.50 | Direct | No recovery on surface 1 |
| 2 | 0.50 | 0.50 | 1.00 | Probe | The right plan depends on the reading |
| 5 | 0.50 | 1.00 | 1.00 | Probe | One plan works on both surfaces even blind |
| 6 | 1.00 | 1.00 | 1.00 | Direct | No extra movement is needed |

At 2 and 5 the planner buys the same movement. Only at 2 does the anticipated observation justify buying it. The exact interval for this example is $[2,5)$. Adding a second probe that works blind on both surfaces at 3 shortens that interval to $[2,3)$, even if its sensor is useless.

## A diagnostic for a finite set of plans

Condition on a fixed paired simulation context. The two worlds are equally probable. A planner knows both response laws and all potential outcomes, but cannot see the active world before acting. Action 0 continues directly. Each optional action $a$ costs the same $0<c<1/2$. Refuse a purchase on a tie with direct. Each suffix $u$ is a fixed continuation from a nonempty finite set. Every world has the same suffix menu for a given motion. Low-level feedback can be part of a suffix.

Let $e_{wau}$ denote the error in world $w$ after $a,u$. The target, motion, response laws and plans stay fixed while only the public tolerance $r$ changes. Other hard failures receive infinite error. Assume deterministic outcomes conditional on the paired context and world. The bit cannot affect physical evolution except through the chosen suffix.

For each motion define three radii in the same units as the error.

$$
m_a=\min_{w,u}e_{wau},\qquad
s_a=\max_w\min_u e_{wau},\qquad
h_a=\min_u\max_w e_{wau}.
$$

- $m_a$ is the first radius at which any outcome can succeed.
- $s_a$ is the first radius at which each world has at least one successful suffix.
- $h_a$ is the first radius at which the same suffix succeeds in both worlds.

These satisfy $m_a\le s_a\le h_a$. For a fixed optional motion write $T_a$ for the total variation distance of the two bit laws, equal to the absolute difference in their probabilities of one. Let $B_a,F_a$ be the best blind and bit-contingent success probabilities before price.

$$
F_a(r)-B_a(r)=\tfrac12 T_a\,\mathbf{1}\{s_a\le r<h_a\}.
$$

Below $s_a$ at least one world cannot be rescued. At or above $h_a$ a common suffix suffices. In between, the successful sets are disjoint and nonempty. Maximizing independently for each bit is then equivalent to identifying the world. The success probability is $(1+T_a)/2$ against $1/2$ blind.

## From a useful reading to a purchase

Compute the interval before testing a model. Take the minimum of an empty set as infinity.

$$
L=\max\left(m_0,\min_{a>0:\,T_a>2c}s_a\right),\qquad
U=\min_{a\ge 0} h_a .
$$

**A refusal without access becomes a purchase with access exactly when $L\le r<U$.** An interval with $L\ge U$ is empty.

Proof. Direct succeeds with probability 0, 1/2 or 1. At zero, a viable extra motion already pays blind since $c<1/2$. At one, there is no improvement left. Direct must therefore have value 1/2, requiring $m_0\le r<h_0$. An extra motion with a common suffix would pay blind, so $r<h_a$ must hold for every such motion, including uninformative competitors. The only remaining way to improve strictly by more than $c$ is for some motion to have $s_a\le r$ and $T_a>2c$. These conditions are also sufficient. This proves the interval, including both boundary conventions.

Perfect revelation sets $T_a=1$ for every optional motion. It changes the lower endpoint only. Under a specified tolerance distribution the switch probability is the mass of this half-open interval, including atoms at its left boundary. Do not select the distribution to enlarge that mass. At an existing operating tolerance keep the original point estimate.

**A prediction check.** With fixed finite error masks, at least one eligible probe, and the same eligible set in truth and prediction, a uniform finite-error bound $\epsilon$ bounds each finite endpoint error by $\epsilon$. Every minimum and maximum above preserves the uniform bound. A decision more than $\epsilon$ from both true finite boundaries is stable under those hypotheses. If a probe crosses the $2c$ channel threshold, or a predicted fall changes feasibility, the argument no longer applies. Report those failures separately. A low average trajectory error does not imply a uniform bound.

## Which planner does this describe?

**The privileged switch rate can underestimate how often a less informed robot benefits from sensing.** Consider two equally likely contexts that look identical before acting. Within each, both surfaces are identical. In the first context plan A always works and B always fails. In the second the roles reverse. Direct and probe have the same continuation outcomes. The bit reveals the context. A planner told the context always continues directly. A planner that only sees the shared history improves from 0.50 to 0.95 net by probing. The two planners condition on different information. This is why the plan requires a separate evaluation with only deployable inputs.

For unequal priors, extra latent states, noisy terminal success, multi-stage observation policies or tolerance-dependent sensor laws, compute values from the actual joint law. A single interval may fail. With public history $x$, a finite menu and a single future reading $z$, define

$$
q_{a,z,u}(x,r)=P(Z_a=z,\ e_{a,u}\le r\mid x),\quad
B_a=\max_u\sum_z q_{a,z,u},\quad F_a=\sum_z\max_u q_{a,z,u}.
$$

Here outcomes refer to potential suffixes under an intervention on the action, with joint dependencies retained. Direct has a constant dummy reading. Integrate over hidden context **before** maximizing. Estimate these quantities with training-only models, evaluate decisions on fresh paired outcomes and report approximation error. A binary-world mask derived from a privileged reset cannot serve as the truth label for an unrestricted controller.

## What has been checked

Run `python revision/recovery_window.py` from the repository root with Python 3.12. No external packages or seeds are required.

- The fixed-motion identity is compared with all bit-to-plan policies for 81 two-by-two error matrices, five bit channels and four tolerances (1,620 checks).
- At a single radius, all 16 binary masks for each of three movements and five channels for each of two probes give 102,400 signed choices. Exact rational arithmetic checks the decision against explicit enumeration. Controls include reversed labels, zero signal, a price tie, a blind competitor and unobserved context.

These are constructed checks of the calculation. They provide no sample of robot performance, evidence of model transfer or independent novelty assessment.
