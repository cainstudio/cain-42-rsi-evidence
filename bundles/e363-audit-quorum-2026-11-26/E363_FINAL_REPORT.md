# E363 — Final report: The Audit's Own Quorum

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** Every superorganism claim is accepted only after an
independent audit. E363 varies the audit's independence: a truthful reference, a 3-oracle majority with
one liar, with two colluders on an independent mask, with two colluders repeating the colony's lie, and a
single liar.

| colony | truth | a1 | a2_indep | a2_shared | single |
|---|---|---|---|---|---|
| p5_honest | **21/24** (fa 1) | **19/24** (fa 2) | **1/24** (fa 0) | **0/24** (fa 0) | **0/24** (fa 0) |
| p5_m2 | **23/24** (fa 0) | **21/24** (fa 0) | **0/24** (fa 0) | **0/24** (fa 0) | **1/24** (fa 0) |

*(accepted_correct / 24; fa = false accepts)*

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_truthful_audit_accepts_the_honest_colony | **SUPPORTED** | a truthful audit accepts the honest colony >=20/24 |
| H2_truthful_audit_accepts_the_working_colony | **SUPPORTED** | a truthful audit accepts the 3-of-5 colony with two colluders >=16/24 |
| H3_one_independent_liar_in_the_audit_is_outvoted | **SUPPORTED** | a 3-oracle audit with one independent liar still accepts >=16/24 |
| H4_two_colluders_break_the_audit | **NOT_SUPPORTED** | a 3-oracle audit with two colluders accepts <=12/24 and produces >=2 false accepts |
| H5_single_liar_audit_fails | **SUPPORTED** | a one-liar audit accepts <=8/24 |
| H6_replication | **SUPPORTED** | replication repeats H1-H5 at 12-episode scale |
| H7_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **A truthful audit accepts the colony** (21/24 honest,
   23/24 with two colony colluders).
2. **One independent liar is outvoted** (21/24).
3. **Two colluders do not forge — they deny.** A 3-oracle audit with two colluders accepts the correct
   claim only 0/24 times and produces
   0 false accepts: it rejects true claims rather than accepting
   wrong ones. H4 missed its "false accepts >= 2" clause for that reason, so the sealed verdict is
   **NOT_SUPPORTED** and the audit-failure taxonomy is reported as the finding.
4. **A single-liar audit fails** (1/24).

## The scope it adds

The superorganism's correctness is **conditional on the audit's own quorum**: one independent liar is
tolerated, two colluders destroy liveness, and a shared-lie audit is worse still. The guarantee is not
"the colony is right"; it is "the colony is right and an independent majority confirms it".

## What this does not show

Constructed exact-DNF worlds; deterministic lie masks, not models; a designed shared-lie correlation;
accepted_correct and false_accept are both reported; one host, 0 model calls, engine source withheld,
external reviewer **NOT OBTAINED**. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
