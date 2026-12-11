# Choosing when to probe

[Protocol frozen before evaluation](protocol.md) · [Full per-cue estimates](results.json)

We evaluated 64 new paired reset seeds (23000–23063, 10,240 MuJoCo rollouts). The pre-action cue reports one of four contexts. Its reliability is a known symmetric confusion probability. All cue values are integrated exactly over the same physical episodes. The cue reflects simulated side information. Reliability was not learned from a real sensor.

![Primary-goal cue reliability results](results.svg)

| Cue reliability | Task model roll frequency | Task success | Gain from cue in first choice | Gain from anticipating trace |
|---|---:|---:|---:|---:|
| 25% (uninformative) | 0% | 60.5% | 0.0 pp | 0.0 pp |
| 70% | 50% | 68.4% | +7.9 pp | 0.0 pp |
| 95% | 50% | 73.0% | +12.4 pp | 0.0 pp |

At the primary goal (4 cm, 15°), using the 95%-reliable cue before the first move improved success by 12.4 points (paired 95% interval +6.1 to +18.4), relative to ignoring it for that choice and allowing it in the continuation. At 70% and 95% reliability, the model selected a short roll for the 20 ms / 0.6 friction cue, a long roll for the 65 ms / nominal friction cue, and long walking for the other two cues. Anticipating the transient never changed the primary first choice of this model. This establishes context-dependent gesture selection under the simulated cue channel. It gives no evidence that the primary rolls were purchased for information.

On the looser secondary goal, the empirical reference's anticipation gain declined from +7.4 pp at chance reliability (interval +2.7 to +12.1), through +2.5 pp at 70%, to zero at 95%. This is a comparator-specific signal. On the tighter secondary goal the task model gained +4.0 pp at 70%, but the changed choice concerned roll duration. None of the tested model/goal/cue cases passed the strict reversal rule. Intervals are pointwise across secondary contrasts. The physical supports were familiar simulated contexts.

To reproduce, use the [task-latent fit data and shared stop-menu collection procedure](../task-latent/README.md) with evaluation seeds 23000–23063. Run `python experiments/adaptation_sweep/when_to_probe.py "$DEV" "$TEST" > cue-results.json` and `python experiments/adaptation_sweep/plot_cue.py cue-results.json results.svg`.