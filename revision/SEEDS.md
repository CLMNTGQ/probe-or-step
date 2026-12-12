# Seed inventory at 30fc84e

Treat the following inclusive ranges as consumed or reserved. This inventory covers reset cohorts and identifiable training and evaluation streams. A number missing from this list is **not** certified unused. Before any future allocation also reconcile local, uncommitted and external runs with the operator. No test seed was selected for the audit.

| Reset IDs | Use and provenance |
|---|---|
| 0–63, 1000–1063 | MicroDuck training and test in experiments/microduck/design.json. 1000 also replayed |
| 2000–2031, 3000–3007, 4000–4031 | RSSM fit, validation and test in experiments/world_model/design.json. Latent split 2000–2023 and 2024–2031 |
| 2040–2047 | Geometry scenarios. Calibration reuses 3000–3007 |
| 5000–5031, 6000–6031, 7000–7031, 8000–8031 | diagnose.py, latent-prediction, reader-transfer and geometry-probe. Geometry oracle reuses 7000–7031 |
| 9000–9063, 10000–10063 | Prior intervention and preview. 10000–10015 reused in weight-shift development |
| 11000–11047, 12000–12063, 13000–13063 | Lateral fit/scenarios/development, test, test preview |
| 14000–14039 | Signed roll fit and development |
| 15000–15039, 16000–16015, 17000–17063 | Adaptation development, oracle check in search.py, frontier evaluation |
| 18000–18047, 19000–19063 | Timing development and test. Post hoc control reuses 18024–18047 |
| 20000–20047, 21000–21063 | Stop-menu fit/discovery and test. 20000–20023 reused for continuous models |
| 22000–22063, 23000–23063 | Task-latent and cue tests. Both reused by availability gate, first also by JEPA diagnostics |
| 28000–28023, 29000–29023, 30000–30023 | Continuous pilot, memory, target replication |
| 31000–31023, 32000–32023 | Active routes and JEPA. Same schedule IDs 31000–31023. Old-cohort comparison reuses the first group |
| 33000–33023, 34000–34063, 35000–35023, 36000–36023 | Later continuous, stream fit, held-out and adaptation studies in research/contact-jepa. Stream action RNG adds 5700 |
| 37000–37023 | Reserved by transfer-protocol.md with schedule IDs 31000–31023 and goal RNG offset 81000. No corresponding transfer results at this commit. Do not assume unused |

Other namespaces include pushing evaluation seeds 92401–92407, delayed releases 90512, planners 312, 550, 4400 + key and 92115, delayed fitting 1160 + k, RSSM fitting 71, latent fitting 843, and recurrent, memory and JEPA fitting 11, 29 and 47. Robot memory uses 11 alone. The planned physical allocation uses 7419 and contains no hardware measurements. Resampling and noise streams are not independent test starts.
