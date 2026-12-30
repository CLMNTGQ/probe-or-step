# Probe-or-Step · AI decisions

These choices define the learning problem, comparison rules and conditions for advancing or stopping a claim. The register keeps decisions that still govern work, including binding stops.

[Architecture decisions](../ADR/README.md) · [Decision history](../docs/decision-history.md) · [Experiment notes](../revision/experiment-notes.md) · [Recording rules](../CONTRIBUTING.md) · [Plan](../nextstep.md)

| ID | Decision | Scope |
| --- | --- | --- |
| [AIDR-0001](0001-separate-the-value-of-history-from-the-value-of-exploration.md) | Distinguish useful feedback from deliberate exploration | Research question |
| [AIDR-0002](0002-use-a-bayesian-reference-with-explicit-information-access.md) | Match information access in the Bayesian comparison | Baseline policy |
| [AIDR-0003](0003-predict-future-embeddings-before-fitting-a-goal-reader.md) | Separate predictive dynamics from the goal reader | Learned-model branch |
| [AIDR-0012](0012-make-measurement-purchase-the-draft-primary-a1.md) | Use fixed-motion measurement purchase as the A1 draft primary | Selected draft · confirmation open |
| [AIDR-0016](0016-compare-keeping-correcting-and-probing-as-separate-interventions.md) | Separate keeping, correcting and probing as interventions | Attribution rule |
| [AIDR-0023](0023-audit-net-gain-against-masked-and-fixed-controls.md) | Require matched controls for net information value | Evaluation rule |
| [AIDR-0030](0030-retain-free-launch-ties.md) | Test every tied free optimum before claiming exploration | Decision criterion |
| [AIDR-0031](0031-bound-sensing-before-changing-motion.md) | Stop exploration studies when sensing cannot change reachable success | Controlled guides · movement claim stopped |

Use the [template](templates/template.md) only for a new decision. Reserve all IDs through AIDR-0031, including gaps. Check history before allocating the next ID.
