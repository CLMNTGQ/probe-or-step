# AI Decision Records · probe-or-step

[Plan](../nextstep.md) · [Other register](../ADR/README.md) · [Companion AIDR](https://github.com/CLMNTGQ/Physical-JEPA/tree/main/AIDR) · [Paper](../paper/main.pdf)

This register covers model choices, observations, learning objectives, metrics and stopping decisions. The date is when the record was written. Linked commits establish the original sequence. Older choices are reconstructed from the cited files and grouped by decision. Accepted means that the choice was used in its stated study. It does not imply a positive result, a frozen confirmatory protocol or release approval. A proposed entry has no experimental result.

| ID | Decision | Status |
| --- | --- | --- |
| [AIDR-0001](0001-separate-the-value-of-history-from-the-value-of-exploration.md) | Separate the value of history from the value of exploration | Accepted |
| [AIDR-0002](0002-use-a-bayesian-reference-with-explicit-information-access.md) | Use a Bayesian reference with explicit information access | Accepted |
| [AIDR-0003](0003-predict-future-embeddings-before-fitting-a-goal-reader.md) | Predict future embeddings before fitting a goal reader | Accepted |
| [AIDR-0004](0004-train-decision-readers-on-the-states-used-at-deployment.md) | Train decision readers on the states used at deployment | Accepted |
| [AIDR-0005](0005-vary-goal-geometry-and-prior-information-before-attributing-a-probe.md) | Vary goal geometry and prior information before attributing a probe | Accepted |
| [AIDR-0006](0006-test-predictive-memory-across-multiple-decisions.md) | Test predictive memory across multiple decisions | Accepted |
| [AIDR-0007](0007-test-adaptive-forgetting-under-hidden-changes.md) | Test adaptive forgetting under hidden changes | Accepted |
| [AIDR-0008](0008-ablate-anticipated-roll-information-at-fixed-mechanics.md) | Ablate anticipated roll information at fixed mechanics | Accepted |
| [AIDR-0009](0009-predict-contact-residuals-with-a-neural-joint-embedding.md) | Predict contact residuals with a neural joint embedding | Accepted |
| [AIDR-0010](0010-audit-the-numerical-planner-before-interpreting-gesture-counts.md) | Audit the numerical planner before interpreting gesture counts | Accepted |
| [AIDR-0011](0011-screen-a-movement-first-primary-with-a-secondary-model-comparison.md) | Screen a movement-first primary with a secondary model comparison | Superseded by [AIDR-0012](0012-make-measurement-purchase-the-draft-primary-a1.md) |
| [AIDR-0012](0012-make-measurement-purchase-the-draft-primary-a1.md) | Make measurement purchase the draft primary A1 | Accepted |
| [AIDR-0013](0013-test-action-menus-delivery-time-and-remaining-recovery.md) | Test action menus, delivery time and remaining recovery | Accepted |
| [AIDR-0014](0014-test-per-contact-information-and-prior-load-order.md) | Test per-contact information and prior load order | Accepted |
| [AIDR-0015](0015-separate-consequence-prediction-from-corrective-feedback.md) | Separate consequence prediction from corrective feedback | Accepted |
| [AIDR-0016](0016-compare-keeping-correcting-and-probing-as-separate-interventions.md) | Compare keeping, correcting and probing as separate interventions | Accepted |
| [AIDR-0017](0017-test-online-adaptation-on-unfamiliar-response-laws.md) | Test online adaptation on unfamiliar response laws | Accepted |
| [AIDR-0018](0018-intervene-on-permission-to-use-a-future-packet.md) | Intervene on permission to use a future packet | Accepted |
| [AIDR-0019](0019-bound-the-value-of-the-current-menu-before-further-training.md) | Bound the value of the current menu before further training | Accepted |
| [AIDR-0020](0020-retain-the-failed-command-calibration-screen.md) | Retain the failed command-calibration screen | Accepted |
| [AIDR-0021](0021-study-the-time-remaining-for-correction.md) | Study the time remaining for correction | Accepted |
| [AIDR-0022](0022-keep-measurement-purchase-separate-from-a-longer-turn.md) | Keep measurement purchase separate from a longer turn | Accepted |
| [AIDR-0023](0023-audit-net-gain-against-masked-and-fixed-controls.md) | Audit net gain against masked and fixed controls | Accepted |
| [AIDR-0024](0024-measure-what-a-correction-message-can-change.md) | Measure what a correction message can change | Accepted for development |
| [AIDR-0025](0025-separate-correction-from-first-choice.md) | Separate the value of correction from the first movement | Accepted for development |
| [AIDR-0026](0026-test-intervals-at-fixed-motion.md) | Check the full price range at fixed motion | Diagnostic accepted, payment claim stopped on this archive |
| [AIDR-0027](0027-separate-launch-floor-and-packet.md) | Separate launch, floor and packet information at a fixed motion | Diagnostic accepted, payment claim on hold |
| [AIDR-0028](0028-bound-correction-capacity.md) | Check available corrections before attributing failure to sensors | Development ceiling only |
| [AIDR-0029](0029-value-a-bit-at-fixed-launch.md) | Value a second observation after a free reading | Controlled decision diagnostic only |
| [AIDR-0030](0030-retain-free-launch-ties.md) | Retain every optimal free launch | Decision diagnostic only |
| [AIDR-0031](0031-bound-sensing-before-changing-motion.md) | Bound the value of sensing before changing the first movement | Controlled decision diagnostic only |

## Add a decision

Follow [adr-tools](https://github.com/npryce/adr-tools) and the [local template](templates/template.md). Use the next available four-digit filename from inside AIDR. The registers have separate counters. When replacing an earlier choice, retain the original evidence, link the two statuses and update this index. For a proposal change the default status to Proposed before committing.

```bash
cd AIDR
adr new "Describe one concrete choice"
```
