# Why a better reading cannot require a different launch here

30 December 2026 · Cycle 23 · [Development plan](DESIGN.md) · [Decision record](../AIDR/0031-bound-sensing-before-changing-motion.md) · [All contexts](results/primary.csv)

**Keep the exploration study closed on these guides.** In all 78 nominal contexts, some launch that is optimal with free sensing remains optimal if both bits are available. This holds for **every prior and every nonnegative fixed fee** under the specified two-world observation model. It follows from the correction sets and the ordering of the two channels. The archived fee grid alone could not establish it.

## Where the opportunity disappears

Use the original full menus, equal priors and a fee of five percentage points. Each row for one goal covers all three masses and every level or link. A shared correction succeeds in both worlds at some launch. In the next column, no single launch can reach the goal in both worlds even with separate corrections. The remaining cases have disjoint successful corrections and a launch that gives the best of both channels among those conflicts.

| Hidden property | Goal (mm) | Cases | Shared correction | No feasible launch for both worlds | Dominant launch in conflicts | Ideal gain above fee | Paid bit wins | Must change launch |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stiffness | −10 | 12 | 6 | 1 | 5 | 5 | 5 | 0 |
| Stiffness | +10 | 12 | 3 | 3 | 6 | 6 | 5 | 0 |
| Relaxation | −10 | 12 | 12 | 0 | 0 | 0 | 0 | 0 |
| Relaxation | +10 | 12 | 11 | 1 | 0 | 0 | 0 | 0 |
| Threshold | −10 | 15 | 15 | 0 | 0 | 0 | 0 | 0 |
| Threshold | +10 | 15 | 11 | 4 | 0 | 0 | 0 | 0 |
| **Total** | | **78** | **58** | **9** | **11** | **11** | **10** | **0** |

The ten paid gains range from **17.99 to 35.13 points** after cost. In the eleventh stiffness case (level 0, 0.55 kg, +10 mm), waiting is the only launch with a successful correction in each world. Waiting gives identical displacement through 100 ms. Perfect identity would add 50 points before cost, yet both bits together add zero. Other launches cannot exploit their better signal. This example separates physical reachability from the quality of the measurement.

No level or link passes both goals at all masses. The secondary 0.42 m/s threshold cap reuses the same 30 contexts and has zero headroom. It is an engineering sensitivity check, with no external justification as a movement budget.

## Derivation

The launch and purchase decisions precede observation. The controller knows the two laws, prior, mass, goal and sensor model. It receives a free bit at 40 ms and, if purchased, another at 100 ms before applying one of 25 velocity corrections. Score the 200 ms endpoint within 2.5 mm of the goal. The hidden world is revealed only in the evaluator's perfect-information comparison, **after** launch.

Write $F_v$, $B_v$ and $P_v$ for optimal free, two-bit and perfect success at launch $v$. Let a star denote the maximum over eligible launches. With fee $c$ in probability units, the gain from buying is bounded by

$$
B^* - c - F^* \leq H-c, \qquad H=P^*-F^*.
$$

1. **A shared correction exists.** Free success is already one. Thus $H=0$.
2. **No launch reaches both worlds.** At every launch one fixed correction achieves all the success available there, possibly zero. Again $H=0$.
3. **Otherwise consider only conflicts.** Let $V$ contain the launches with nonempty disjoint correction sets. At each such launch selecting a successful correction is equivalent to correctly identifying the world. The controller can always guess the more likely world, matching or beating every launch outside $V$. Perfect identity gives $P^*=1$.

At a midpoint threshold, orient the bit so it reports the more likely world given its value under equal priors. For absolute mean displacement gap $g_t(v)$ in mm at time $t$ and Gaussian noise standard deviation 1.5 mm, the symmetric error is $q_t(v)=\Phi(-g_t(v)/3)$. With prior $p$ on world 1, the best free rule either trusts the bit or always chooses one world. This gives

$$
H=\min\left(p,1-p,\min_{v\in V}q_{40}(v)\right).
$$

For equal priors and two independent symmetric bits, disagreement is resolved by the more reliable bit. Agreement already favors the same answer. The two-bit error is therefore the smaller of the two errors, including the tie case. With unequal priors the joint decoder can use both bits.

### Why the launch conclusion extends beyond three priors

In **all 11** remaining contexts, one $v_0$ in $V$ maximizes both gaps over $V$. For each bit, a channel with error $q$ can reproduce any less reliable one with error $r$ by independently flipping its output with probability $(r-q)/(1-2q)$. If $q=1/2$, the channels are already equally uninformative. Independence given the world makes the same construction valid jointly. A correction at $v_0$ can realize either world-specific success pattern. It can therefore match any competitor's decision rule, including one using only the early bit. An optimal deterministic rule does at least as well as that randomized construction. This proves that $v_0$ is both a free and a paid optimum at every prior. A fixed price cannot break this overlap.

This argument needs the ordering of **both** channels. Simply giving perfect identity to every launch could erase a real benefit of changing motion. A [synthetic test](test_bounds.py) demonstrates this failure with two launches that favor different bits. Changing launch gains 14 points after cost while the same comparison under perfect information gives zero.

## Controls and limits

For the set $S$ of all free optima, the actual additional margin of moving away is $B^*-c-\max(F^*,\max_{v\in S} B_v-c)$. We require it to be strictly positive and the paid score after cost to exceed the conditional exchange. Exchange draws the later bit from its distribution given the early bit, preserving launch and decoder. Ties within $10^{-12}$ probability units stay in $S$. Decline purchase on ties. Charge once. The comparison also preserves no correction, blind correction, waiting and the matched free launch.

- [Primary table](results/primary.csv) includes the secondary cap. Filter `cap=0.6` for the 78 full-menu cases. Scores, headroom and signed margins are probabilities. The fee is in percentage points. `ideal_extra` replaces both paid alternatives with perfect identity. A negative margin describes forcing a purchase.
- [Price grid](results/grid.csv) summarizes 1,296 repeated decisions over the original priors, fees and menus. All 1,116 fixed-launch rows and all price choices match the archives. The rows share trajectories and do not supply independent evidence.
- [Threshold stress](results/stress.csv) reoptimizes under the true prior and stiffness with nominal bit thresholds. All 270 comparisons have zero headroom. This leaves the [frozen controller's regret](../active_test/README.md) unchanged. The all-prior proof above concerns nominal midpoint channels.
- The [stiffness and relaxation](../fixtures/results/checks.csv) and [threshold](../active_test/results/checks.csv) refinement records have zero binary label flips. Certificates use the archived endpoints and means. Model uncertainty, hardware, delays, launch-dependent fees and correlated noise require separate analysis.

The proof concerns the two controlled archives. The [single-bit audit](../measurement22/README.md) measures identification. Open-loop displacement forecasts from Study 01 omit the 100 ms correction. Neither supplies a robot decision result. Preserve A1 and the walking hold. Reopen only for a separately motivated task with an externally justified action constraint, positive headroom above cost on both goals and a real tradeoff between sensing and motion. Freeze that test before simulation.

## Reproduce

From this directory, using Python 3.12 and the standard library, run the following. The scorer does not import either original simulator. The tests independently reconstruct success masks and channel order from decimal strings.

```bash
sha256sum -c SHA256SUMS
python -B -m unittest -v
work=$(mktemp -d)
python -B bounds.py "$work"
diff -r results "$work"
```
