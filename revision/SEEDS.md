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

## Phase 3 development only, 2026-12-12

Also exclude smoke reset 999 documented in research/microduck-sim/README.md. Reused original training resets 0–31 for design and 32–63 for validation. New MuJoCo dense menu used 2026121200–2026121231 for design and 2026121232–2026121263 for validation. Reset 2026121200 was also replayed for integrity. NumPy SeedSequence [20261212,3,0,stream] uses stream 1 for pushing noise, 10–15 for calibration and crossed pilot fits and 20–25 reserved for resampling (only 23 needed the power simulation). No new test streams allocated.

## Phase 3 amendment 2 · development only

Exclude new reset IDs 2026121300–2026121363. The first 32 determine the alternative approach and the last 32 validate it. B subdivides the first 32 into two groups of 16 for fitting and selection. Reserve [20261212,3,0,stream] for streams 30–49, with 30–33 for A calibration and validation, 34–37 for precision when identified, 40–42 for B contexts and pools, and 44–47 for paired intervals. No evaluation seed allocated for the confirmatory study.

## Phase 3 amendment 3 · development only

Exclude 2026121400–2026121431 for mechanical screening and 2026121432–2026121463 for independent validation of 0.20 versus 0.22 m/s. Streams 50–51 for calibration and validation, 52–53 for precision and 54–55 for paired intervals in the same namespace. The first amendment 2 reset 2026121300 was also replayed for integrity.

## Phase 3 amendment 4 · A1 development only

Reuse ordinary branches 2026121300–2026121363 for fitting and 2026121400–2026121463 for calibration. Exclude new development validation resets 2026121500–2026121627, with 2026121500 replayed for integrity. Reserve streams 60–79 in the same namespace. Stream 60 generates pushing noise, 61–62 priors, 63–64 fits, 65–66 power simulations and 67–68 crossed pilot intervals. No confirmatory test seed allocated.

## Phase 3 amendment 5 · development only

Exclude walking 2026121700–2026121827. First reset also replayed for integrity. Reuse A1 fitting and calibration banks and the old development validation slice for neural selection only (first 128 of the 512 earlier push validation draws). Reserve streams 80–99. Stream 80 creates new pushing sensor noise, 81–82 teacher transforms, 83–84 neural initializations, 85–90 calibration, selection and validation priors, and 91–92 diagnostic resampling. No test seeds chosen.

## Phase 3 amendment 6 · timing development

Reserved 2026121800–2026121831 for design and 2026121832–2026121863 for validation, only for the two-decision MicroDuck bank. Development streams [20261212,3,0,100–109] reserved for pushing sensor noise and paired descriptive intervals. No confirmatory seeds.

The timing pilot consumed all 64 reserved development resets, including an integrity replay of 2026121800. Stream 100 supplied pushing noise and 101–102 supplied paired intervals.

## Phase 3 amendment 7 · development only

Reserve 2026121900–2026121947 for design and 2026121948–2026121995 for validation. Use [20261212,3,0,110] for common pushing noise, 111–112 for resampling, reserve through 119. Every physics variant of a given start shares the same reset ID. No test seed.

All 96 amendment 7 development resets were consumed. IDs 2026121900 and 2026121948 were also replayed for integrity. Streams 110, 111 and 112 were used as specified.

## Phase 3 amendment 8 · development

Replay 2026121900–2026121947 for prefix extraction only. Exclude new validation resets 2026122000–2026122031. Reserve [20261212,3,0,120–139] for the prefix study. No test allocation.

Consumed 2026122000–2026122031, replayed 2026122000 and 2026122016 for integrity. Used streams 120 for noise, 121–124 for permutation, 125–128 for direct tree seeds, 129–130 for intervals, and 131 for the post hoc diagnostic.

## Phase 3 amendment 9 · development only

Reuse stream-fit (34000–34063, split 48/16) and the existing prefix bank solely as development. Reserve walking 2026122100–2026122131 for design and 2026122132–2026122163 for validation. Reserve [20261212,3,0,140–159] for load-memory diagnostics, common pushing noise, trees and bootstrap. No test allocation.

Consumed all 64 walking development starts. ID 2026122100 also served for preflight and equilibrium, 2026122100 and 2026122132 for replay, all 64 for paired reset checks. Streams 140–141 supplied archive resamples, 142 common pulse noise, 143–145 tree seeds and 146–147 paired resamples. Keep the rest of the block reserved.

## Phase 3 amendment 10 · consequence prediction development only

Reuse 2026121900–2026121947 solely for training and sensor recovery. Reserve 2026122200–2026122231 for walking development validation. Reserve [20261212,3,0,160–179] for this diagnostic. Use 160 for training pulse noise, 161 for validation noise, 162–166 for five training initializations, 167–168 for paired descriptive resampling. No test allocation.

Consumed all 32 reserved validation starts. Preflight replay used 2026121900. Independent sensor-window checks reused 2026121900, 2026122200 and 2026122231. Streams 160–168 used as specified. Training seeds 265892955, 766225661, 1632150836, 1668660879 and 2010924130 were shared across tasks and neural methods. Same-seed replays verify integrity only. Keep 169–179 reserved.

## Phase 3 amendment 11 · feedback replay

Reuse only amendment 10 train and development validation observations, archived initializations 162–166 and pulse streams 160–161. Reserve 180–184 for paired adapter and recurrent fits and 185–186 for paired intervals in the same [20261212,3,0,stream] namespace. No new test or simulation IDs.

Used streams 180–184 (662962742, 154680447, 1097715667, 2116454434, 1615371594) and 185–186. Same-seed replay is for internal verification. No additional starts were collected.

## Phase 3 amendment 12 · three interventions

Reuse the amendment 10 training and validation starts, forcing the same first action per fit as in amendment 11. No new test or reset IDs. In the development namespace [20261212,3,0,stream], retain archived pulse draws 160–161 and base fits 162–166. Reserve 190–191 for extra pulse noise, 192–196 for matched neural fits, 197–198 for descriptive resampling. All validation settings were previously seen.

Stream 199 is reserved for the post hoc paired pulse-grid control, with the same starts and noises.

Amendment 12 consumed streams 190–199 as recorded. All prior reset IDs were reused, with 2026121900 for preflight and 2026121900, 2026122200 and 2026122231 for independent replay of selected sequences. The repeated neural fits used identical seeds for verification only.

## Phase 3 amendment 13 · hybrid development

Retain previous first-action proposal fits 162–166 and all earlier exclusions. Reserve development streams [20261212,3,0,200–219]. Use 200 for interior physical pairs, 201 for exterior pairs, 202 for common fresh sensor innovations, 203 for the earlier four-mode pulse replication, 204–208 for paired neural initializations, 209 for randomized quadrature, 210 for paired resampling and 211 for the replication intervals. No new test starts or seeds.

Consumed 200–211 for development. The five paired initializations were 2144690261, 707853297, 396216242, 372726114 and 2028559896. The wider grid and repeatability checks reused these streams. Streams 212–219 remain reserved.

## Phase 3 amendment 14 · Online adaptation in simulation

Retain every exclusion above including 200–219. Reconstruct the frozen common proposals (160–166). In [20261212,3,0,stream] reserve 220–239 for development. Use 220 for physical settings, 221 for common noise, 222 for calibration Sobol points, 223 for hypothesis Sobol points, 224 for prospective draws, 225–229 for paired initializations and 230 for crossed resampling. Reserve 231–239. No confirmatory allocation.

Consumed 220–230 as planned. Paired neural seeds were 917139074, 415197520, 1203994458, 2086408512 and 584198060. Repeated fits and archive checks reuse the same streams for verification. The post hoc checks consume no new randomness. Keep 231–239 reserved.

## Phase 3 amendment 15 · Paired physical forks

Retain every prior exclusion through stream 239 and reset 2026122231. Reserve new development resets 2026122300–2026122331 for walking fit, 2026122332–2026122363 for walking validation. First and last may be replayed for integrity. In [20261212,3,0,stream] reserve 240–259. Use 240 and 241 for push fit and validation objects, 242 and 243 for ordinary packet noise, 244 for physical quadrature, 245–249 for paired fits and 250–251 for crossed intervals (walking, pushing). Keep 252–259 reserved. No test seed.

Consumed all 64 development resets and streams 240–251 as planned. Paired initializations were 1902813506, 807621550, 430535021, 623101704 and 935119804. The repeated fits, alternative scoring checks and pulse integration reused consumed inputs only. Uninterrupted walking replay reused 2026122300 and 2026122363. Keep 252–259 reserved. No test allocation.

## Phase 3 amendment 16 · Command calibration

Development only. Keep all earlier exclusions. Allocate 2026122400–2026122431 to fit and 2026122432–2026122463 to validation in walking. Use streams 260 and 261 for pushing fit and validation objects and 262 and 263 for respective approach noise in [20261212,3,0,stream]. Reuse starts across grids and controls. The timing check reuses 2026122300. No external run ledger was available beyond this repository. No test allocation.

Consumed 2026122400–2026122463 and streams 260–263 for the paired command study. Boundary replay repeats 2026122400, 2026122431, 2026122432 and 2026122463. No test seed used.

## Development 1B · Correction window

Reuse only the amendment 16 fitting and validation starts, streams and split above. The longer command and matched wait share these same previously inspected starts. The Physical-JEPA bank uses reset IDs 62130000 + 100 × family + edge (448 families, edges 0–14) and fit seeds 62181–62185. Its initial smoke resets 2026122300–03 were already consumed by amendment 15. Exclude all of these from any future confirmation. No new physical or training seed allocation.

## Shared floor sweep · development only

Reuse the previously exposed Physical-JEPA families 256–271 for lookup and 320–351 for evaluation. Keep earlier exclusions. Add second reset 72130000 + 100 × family + 14, paired with 62130000 + 100 × family + 14. Use 72130001 for the descriptive family bootstrap. No confirmation allocation. See [the common design](../sweep/DESIGN.md).
