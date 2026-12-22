# Can one bit choose the right correction?

23 December 2026 · Study 02 · Historical two-tile simulation · [Design before scoring](reveal_design.md) · [Code](../sweep/reveal.py) · [Summary](../sweep/reveal/summary.csv) · [Every cell](../sweep/reveal/cells.csv)

## Verified progress

After the arc, an oracle that chooses between **two corrections** retains **320 of 329** additional successful states available to an oracle that knows both the launch and the floor. The distinction that matters for action can cross the boundary between floor types. In 24 of 23,040 rows the best binary message beats even the better of the two identity labels chosen separately for each row.

A launch label alone is worth more on average than floor identity after each prefix. Both values are small. A model could distinguish the surfaces correctly and still leave the better correction unresolved.

| Information added | Forward mean | Forward maximum | Arc mean | Arc maximum |
| --- | ---: | ---: | ---: | ---: |
| Floor alone | 0.0011 | 0.1563 | 0.1367 | 1.5625 |
| Launch alone | 0.0282 | 0.4688 | 0.2615 | 1.8750 |
| Both labels | 0.0293 | 0.4688 | 0.3570 | 2.8125 |
| One bit selecting between two corrections | 0.0293 | 0.4688 | 0.3472 | 2.6563 |
| Floor given launch | 0.0011 | 0.1563 | 0.0955 | 1.5625 |
| Launch given floor | 0.0282 | 0.4688 | 0.2203 | 1.7188 |

All entries are gains in success percentage points. The first four rows use the best correction without a message as the reference. The last two use a known launch or floor, respectively. Maxima are across 144 load, tile and radius cells, each averaging 32 families and five goals. The grid mean weights these cells equally. The four states in each row are equally likely by construction.

## Failures and limitations

- **No message pays five points in any goal-averaged cell.** Even giving both labels after the arc improves at most 2.8125 points. This stops the five-point claim for the specified comparison. Changes of motion, missing knowledge of the family and richer sources of uncertainty remain outside this calculation.
- **One bit fails to attain the oracle in nine arc rows** from six families. Covering every feasible state there requires at least three corrections. The 97.3% ratio measures the fraction of a small improvement retained. Absolute success after the arc rises from 23.7999% with no message to 24.1471% with the bit and 24.1569% with both labels.
- **The result depends on the task.** Of 296 arc rows gaining from both labels, 289 involve the goal at (180, −70) mm. At this goal alone, 23 of 144 cell means exceed five points with both labels, with a maximum of 14.0625. No other goal crosses this threshold. [All goals](../sweep/reveal/goals.csv) remain in the analysis.
- **The evaluator has privileged information.** It knows the family and every possible correction outcome. It chooses the pair of actions and can encode the answer using these outcomes. A launch label is an index into two sampled starts. No sensor is shown to recover either that index or the optimal message on a new start. A family-specific no-message policy is also privileged. This comparison gives no population bound on learned packet value.

## Four possible states, eight corrections

Each row fixes an exposed family (320–351), load, tile pair, prefix, goal and radius. Each prefix therefore contributes $32\times3\times12\times5\times4=23{,}040$ rows. A state $s=(d,w)$ combines a launch draw $d$ and a floor $w$. The 60-tick prefix is either forward (command 6) or arc (command 2). Each correction $b$ lasts 20 ticks. Set $Y_{sb}=1$ if the endpoint is within the radius and minimum trunk alignment reaches 0.5. Keep all failures and the identical-floor control. Comparisons reuse trajectories, with family as the independent unit.

For a partition $P$ of the four states the best expected success is

$$
V(P)=\frac14\sum_{G\in P}\max_b\sum_{s\in G}Y_{sb}.
$$

With no message all states belong to one group. Floor and launch each form two groups. Knowing both gives four singletons. Write the values as $V_0,V_F,V_D,V_{FD}$. The incremental value $V_{FD}-V_D$ recovers the [earlier floor opportunity](decision_boundary.md) exactly for every row. The 88 disjoint arc events on 46,080 single launches collapse to 84 rows because four have events on both launches. The signed interaction $V_{FD}-V_D-V_F+V_0$ is positive on 24 arc rows and negative on 64, averaging −0.0412 points. It vanishes on all forward rows. The [historical packet interaction](decision_boundary.md) compares motion prefixes and is a separate quantity.

The best unrestricted binary message has value

$$
V_1=\frac14\max_{a<b}\sum_s\max(Y_{sa},Y_{sb}).
$$

A one-bit decoder can select at most two actions. Conversely, after fixing a pair, an informed encoder can select a successful member whenever one exists. This proves equality and allows a check by enumerating the 16 binary encodings of four states. The gains above no message are $25$ times the number of additional successful states divided by the row count, in points. After forward motion both labels and the best bit each add 27 state successes. After the arc they add 329 and 320. The extra 24 over the better identity label amount to 0.0260 points.

## A concrete exception

This example was selected after scoring. In family 328 at 120 g after the arc, use tile pair A and 5, goal (180, −70) mm and a radius of 10 mm. The [archive test](../sweep/test_reveal.py) checks all 32 outcomes in this row.

| Launch | Floor A, successful corrections | Floor 5, successful corrections |
| --- | --- | --- |
| First | 0, 1, 3, 7 | 7 |
| Second | 0, 1, 3, 7 | 5 |

Floor alone cannot distinguish the two launches on tile 5. Launch alone cannot distinguish the two floors on the second launch. Either label covers three states. The binary question “Will command 7 still work?” identifies the one exception where switching to command 5 completes the task. Whether an observation can predict that exception before committing remains open.

## Additional question after the first results

After seeing the floor, launch and action-bit values, we saw that 289 of 296 arc rows gaining from full revelation involved goal 2. A world model would ideally encode the response before the goal is supplied. We therefore specified a further descriptive check, after those outcomes and before computing this comparison.

For each family, load, tile pair and prefix, require one fixed partition of four states across all 20 goal and radius queries. Allow the pair of output corrections to depend on the query and the partition. Maximize average success over the eight partitions up to a swap of bit names. Compare against both a query-dependent bit and the better fixed label (launch or floor) over all queries. Count contexts with a gain at any query, at multiple queries and at multiple distinct goals. Count contexts where requiring one common bit sacrifices value. A zero sacrifice on contexts with a single informative query is automatic and provides no evidence of transfer. This oracle also knows every outcome. No new operating point is selected.

[With the partition fixed across queries](../sweep/reveal/shared.csv), the best bit retains the same score on both prefixes. Of 1,152 arc contexts, 286 have at least one query where information helps, only ten have several, and just three span several goals. Of 1,152 forward contexts, 15 have one informative query and none have several. The apparent stability of the bit across tasks therefore has little evidence behind it. The encoding may change between families.

## What to test before transferring a world model

Even accurate predictions of differences between uninterrupted commands leave this decision unresolved. The eight alternatives here start **after the same history**. They require a joint forecast of corrections conditional on that history. A test of this hypothesis should compare the predicted gain from switching correction with the gain from knowing the floor alone. First require a numerically accepted simulator and multiple conflicting queries per context. Then use only observations up to the decision tick to choose between two candidate corrections proposed from public evidence. Keep the candidate pair fixed across packet, masked and shuffled arms. Compare conditional regret with all eight actions and check gain over the free reference after price. If a legal packet fails to improve on masking, stop the claim about observed information. No Study 01 forecast or new Démiurge trajectory entered this calculation. [A1](A1.md) and the original decision benchmark are unchanged.

## Reproduction

Run from the repository root with Python 3.12.16 and NumPy 2.3.5. The prior replay checks the original manifest and decision archives. [Nine checks](../sweep/test_reveal.py) include all 4,096 binary tables on a three-action menu, state swaps, conflicting queries, ties at the fee, unreachable states and exact agreement with both historical oracle arrays.

```bash
set -eu
bash sweep/verify_radius.sh
python sweep/test_reveal.py
out=$(mktemp -d)
python sweep/reveal.py "$out"
for name in cells summary goals shared; do
    cmp "$out/$name.csv" "sweep/reveal/$name.csv"
done
```
