# Measurement timing in simulation

**Current paper.** [Pre-action net gain, calibration and regret](../paper/main.pdf) uses an [exact calculation and a shared MuJoCo experiment](../sweep/README.md). [Archived studies](../paper/appendix.md) retain the separate A1 draft. The new sweep found no joint candidate. No confirmatory design or hardware run is active.

**Earlier work.** In [development 1B](correction_window.md), an extra 100 ms creates disjoint corrections on 2/32 walking starts. The history policy gains zero from access at that duration. Keep [A1](A1.md) as the draft primary. [Data and reproduction](correction_data.md) · [Decision](../AIDR/0022-keep-measurement-purchase-separate-from-a-longer-turn.md).

The [calibration pilot](CALIBRATION.md) found a useful reading on pushing, but both tasks failed the full feasibility screen. [Results by grid](CALIBRATION_TABLES.md) · [Earlier archive analysis](WINDOW.md). No neural training, primary change or confirmatory run.

| Question | Record |
|---|---|
| What must change before a new experiment? | [Plan for 4/5 per criterion](PLAN_4.md) · [Prior comparison](WINDOW_PRIOR.md) · [Design](WINDOW_DESIGN.md) · [Curves and tables](WINDOW_TABLES.md) · [Reproduction](WINDOW.md#audit-and-replay) |
| Where could the decision change? | [Analytical design check](RECOVERY_WINDOW.md) · [Closest prior work](RECOVERY_PRIOR.md) · [Evidence requirements](SCORECARD.md#minimum-standard-for-the-next-review) |
| Does the measurement justify the movement? | [Paired study and bound](FORK.md) · [Results and worked example](FORK_TABLES.md) · [Per-context values](fork_contexts.csv) |
| Can the controller recognize a mismatch? | [Plan and interpretation](ADAPT.md) · [Results](ADAPT_TABLES.md) · [Paired replay](ADAPT_AUDIT.md) |
| Does a learned pulse model help time the measurement? | [Hybrid pilot](HYBRID.md) · [Results and crossed policies](HYBRID_TABLES.md) |
| Keep, correct or probe? | [Paired interventions](BRANCHES.md) · [Results](BRANCH_TABLES.md) |
| Can feedback rescue the plan? | [One update](FEEDBACK.md) · [Paired results](FEEDBACK_TABLES.md) |
| Which command prevents recovery? | [Consequence prediction](CONSEQUENCES.md) · [Tables](CONSEQUENCE_TABLES.md) |
| Does prior load order improve timing? | [JEPA plan](JEPA_PLAN.md) · [Memory results](MEMORY.md) · [Earlier contact study](PREFIX.md) |
| Does correction remain possible? | [Recovery screen and reproduction](RECOVERY.md) |
| When does one command of delay matter? | [Proposal](WORLD_MODEL_PROPOSAL.md) · [Evidence and reproduction](TIMING.md) |
| What if the actions available later change? | [Action sets and outcome models](MENUS.md) |
| Should the robot pay for a measurement at all? | [A1 and the analytic reference](A1.md) |
| Does changing the motion help? | [Matched approach attempts](DEVELOPMENT.md) |
| Which conclusions survive the audit? | [Audit](AUDIT.md) · [Claim ledger](claims.csv) · [Literature](PHASE2.md) |
| What is still pending? | [Journal](JOURNAL.md) · [Protocol history](protocol.md) · [Seed exclusions](SEEDS.md) · [Scorecard](SCORECARD.md) |

The study remains in simulation. The protocol is unfrozen. The [companion layout](../paper/README.md) preserves the scientific content of the original manuscript. See the [joint development plan](../nextstep.md), [architecture records](../ADR/README.md) and [AI records](../AIDR/README.md).
