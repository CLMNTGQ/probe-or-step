# Does training the decision reader on predicted states improve planning?

![Latent architecture](architecture.svg)

The encoder and transition checkpoints come from the [latent prediction experiment](../latent-prediction/README.md). Their weights stay frozen. Each logistic reader uses the same eight labeled starts (2024–2031), containing 320 paired branch outcomes. We vary the inputs used during fitting: either measured terminal embeddings or predicted terminal embeddings from the stage where decisions will be made. The observed-state fit is shared in effect across stages. The predicted-state fits are stage-specific. Both use standardized features and C=1.

![Comparison at both decision stages](protocol.svg)

The new test grid contains 32 starts (7000–7031), each with three simulated contact settings, two first movements, five continuations and two walking schedules. Predictions at either stage have no access to the terminal observation at test time.

| First-action reader / continuation reader (training inputs) | Latent, short | Latent, long | Observation predictor, short | Observation predictor, long |
|---|---:|---:|---:|---:|
| Observed / observed | 17/64 | 0/64 | 0/64 | 0/64 |
| Observed / predicted | 12/64 | 33/64 | 2/64 | 43/64 |
| Predicted / observed | 33/64 | 0/64 | 0/64 | 0/64 |
| Predicted / predicted | 24/64 | 24/64 | 44/64 | 44/64 |

Each column covers the two familiar supports. For the latent encoder, the fully matched minus observed-only difference was +10.9 percentage points short (paired 95% interval −4.7 to +26.6) and +37.5 long (+26.6 to +48.4). On the held-out 40 ms interpolation setting, fully matched readers gave 31/32 short and 0/32 long for the latent encoder, and 29/32 and 22/32 for the observation predictor. Intervals bootstrap the 32 paired starts and condition on the fixed fit. No physical trials or retraining of either backbone took place.

![MuJoCo fixed-camera replay and paths](mujoco-cd.jpg)

First fresh seed (7000), 65 ms support, 2.2 s schedule. Rows show fixed continuations C and D after the same pivot. All 110 trunk poses per branch were checked against the stored sequences. Maximum dwell position errors were 5.17 and 0.75 cm respectively; maximum heading errors were 9.67 and 2.87 degrees. Both remained upright. Rendered with unmodified [Pollen Robotics meshes](https://github.com/pollen-robotics/microduck_rl), panels under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

[Per-case decisions](decisions.csv) · [All stage combinations](summary.csv) · [Paired improvements](paired.csv)

## Reproduction

Use the [previous experiment environment](../latent-prediction/README.md#reproduce) and its original training sequences. From the repository root:

```sh
python experiments/world_model/collect_latent_test.py --start 7000 --rl /tmp/probe-microduck-rl --walk /tmp/probe-walk.onnx --output /tmp/duck-reader-test
python experiments/world_model/reader_transfer.py --data /tmp/duck-sequences --test /tmp/duck-reader-test --weights research/latent-prediction --output /tmp/duck-reader-results
MUJOCO_GL=egl python experiments/world_model/render_reader_pair.py --rl /tmp/probe-microduck-rl --walk /tmp/probe-walk.onnx --data /tmp/duck-reader-test --output /tmp/duck-reader-results/mujoco-cd.jpg
```

The vector diagrams can be regenerated with Graphviz from the adjacent DOT sources.
