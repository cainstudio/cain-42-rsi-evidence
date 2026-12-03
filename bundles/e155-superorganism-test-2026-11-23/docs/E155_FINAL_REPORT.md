# E155 Final Report — The Superorganism Test

CAIN-42 · FIRME AI CORPORATION · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Preregistration `a03a853c520bab489515a50b9a762fdf85c2b284cb54fbd481f1912abb780b21`.

**NAME_RULE outcome (amended rule, decisive): AGI-RSI research organism. Original rule alone: AGI-RSI research organism.** Superorganism capability is NOT supported by E155. Contrasts that failed: S1_bool_vs_GEN: NOT_TESTABLE, replication NOT_RUN; S1_bool_vs_Sb: NOT_TESTABLE, replication NOT_RUN; S1_opt_vs_GEN: NOT_TESTABLE, replication NOT_RUN; S1_opt_vs_So: NOT_TESTABLE, replication NOT_RUN.

Colony system (chosen from development data only): {"bool": "Cb1_final", "opt": "Co1_final"}.

| ID | Verdict | Detail | Replication |
|---|---|---|---|
| S1_bool_vs_GEN | `NOT_TESTABLE` / amended `NOT_TESTABLE` | Cb1_final and GEN_final are the same researcher | NOT_RUN / amended NOT_RUN |
| S1_bool_vs_Sb | `NOT_TESTABLE` / amended `NOT_TESTABLE` | Cb1_final and Sb_final are the same researcher | NOT_RUN / amended NOT_RUN |
| S1_opt_vs_GEN | `NOT_TESTABLE` / amended `NOT_TESTABLE` | Co1_final and GEN_final are the same researcher | NOT_RUN / amended NOT_RUN |
| S1_opt_vs_So | `NOT_TESTABLE` / amended `NOT_TESTABLE` | Co1_final and So_final are the same researcher | NOT_RUN / amended NOT_RUN |
| T1_bool | `NOT_TESTABLE` | Cb1_final and GEN_final are the same researcher |  |
| T1_opt | `NOT_TESTABLE` | Co1_final and GEN_final are the same researcher |  |
| P1_Cb1_final | `NOT_TESTABLE` | Cb1_final and G0 are the same researcher |  |
| F1_Cb1_final | `NOT_TESTABLE` | Cb1_final and G0 are the same researcher |  |
| P1_Cb2_final | `NOT_TESTABLE` | Cb2_final and G0 are the same researcher |  |
| F1_Cb2_final | `NOT_TESTABLE` | Cb2_final and G0 are the same researcher |  |
| P1_Co1_final | `NOT_TESTABLE` | Co1_final and G0 are the same researcher |  |
| F1_Co1_final | `NOT_TESTABLE` | Co1_final and G0 are the same researcher |  |
| P1_Co2_final | `NOT_TESTABLE` | Co2_final and G0 are the same researcher |  |
| F1_Co2_final | `NOT_TESTABLE` | Co2_final and G0 are the same researcher |  |
| P1_GEN_final | `NOT_TESTABLE` | GEN_final and G0 are the same researcher |  |
| F1_GEN_final | `NOT_TESTABLE` | GEN_final and G0 are the same researcher |  |
| P1_Sb_final | `NOT_TESTABLE` | Sb_final and G0 are the same researcher |  |
| F1_Sb_final | `NOT_TESTABLE` | Sb_final and G0 are the same researcher |  |
| P1_So_final | `NOT_TESTABLE` | So_final and G0 are the same researcher |  |
| F1_So_final | `NOT_TESTABLE` | So_final and G0 are the same researcher |  |
| X1 | `DESCRIPTIVE` | {"proposed": 0, "champion": 0, "accepted": 0, "accepted_from_other_domain": 0} |  |
| M1 | `DESCRIPTIVE` | {"entries": {"colonies": 72, "GEN": 72, "Sb": 36, "So": 36}, "note": "each proposal read at most the last 32 entries of its own store; the four colonies share one store"} |  |

Development: 216 candidates, classes {"NON_BEHAVIOURAL": 85, "ALGORITHM_CHANGE": 127, "NO_CHANGE": 3, "INVALID_RUNTIME": 1}; accepted {"Cb1": [], "Cb2": [], "Co1": [], "Co2": [], "GEN": [], "Sb": [], "So": []}; model spend $0.59.

## Disclosures
* The public name was changed to 'superorganism' on 2026-11-23 by owner decision before any E155 data existed; the binding NAME_RULE, not the rename, decides the outcome. The owner stated the name changes back if the test is not passed.
* Amendment 1 (owner-approved before any E155 data) added gain-only and discovery conditions to every decisive contrast and replication. name_rule_outcome uses the amended rule; name_rule_outcome_original is the original rule alone.
* Development acceptance and the colony-system choice still use U (which rewards spending less), so a failure under the amended rule may partly reflect arms selected for frugality rather than only a lack of capability.
* The colony system of each domain is chosen from development data only.
* A contrast between identical researchers is NOT_TESTABLE and counts as not supported.
* The preregistered power statement covers the bool domain only: the paired-dU standard deviation of the opt domain was never estimated, and the opt domain was calibrated on 6 problems per family with G0 only.
* The four colonies share one memory; the single lineages have private memories.

## Limits
* both domains are constructed research problems built by the same team; the opt domain is new and only calibrated on G0
* one model family (claude-haiku-5-5) writes every candidate
* same host and administrative domain; no outside reviewer
* external benchmarks BLOCKED
* procedure source is never published (owner directive)
