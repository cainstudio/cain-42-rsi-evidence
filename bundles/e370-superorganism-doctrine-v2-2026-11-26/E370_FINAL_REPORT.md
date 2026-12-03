# E370 — Final report: The Superorganism Doctrine and Falsification Table

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: DOCTRINE_V2_VERIFIED.** The scoped claim, consolidated: eight supporting bundles re-verified from clean
copies, each bound to its OMEGA seal and Merkle root, and six conditions each with an explicit falsifier.

| condition | statement | evidence | falsifier |
|---|---|---|---|
| **C1** | quorum: n > 2m honest members | E356, E359, E360 | a colony with n <= 2m that is correct under collusion |
| **C2** | cost: >= 20 rows; more budget does not fix a lost quorum | E360, E361 | a lost quorum repaired by budget alone |
| **C3** | targeting: boundary-row liars obey the same law | E362 | a targeted liar that breaks n > 2m at the same majority |
| **C4** | audit: the accepting audit needs its own independent majority | E363 | a two-colluder audit that still accepts true claims without cost |
| **C5** | drift: class-complete certificate; rotating sweep covers the outside | E353, E350 | an out-of-class drift that survives a full rotation |
| **C6** | scope: collective correctness under Byzantine error, not general research superiority | E155, E79, E157 | a general research task where the single beats the colony at matched cost |
| **C7** | independence at every layer: data, audit and anchor honest majorities must fail independently | E366, E367, E368 | a correlated honest channel that leaves the colony correct at 5% or more |

## Supports (clean-copy)

| study | what | verifier | seal | root match |
|---|---|---|---|---|
| E356 | one liar; colony correct, single not | 36/36 checks passed | OMEGA-000000370 | True |
| E359 | quorum boundary n > 2m | 21/21 checks passed | OMEGA-000000378 | True |
| E360 | same law, liveness-repaired | 21/21 checks passed | OMEGA-000000380 | True |
| E361 | cost curve: 20 rows enough | 21/21 checks passed | OMEGA-000000381 | True |
| E362 | targeted boundary-row liars | 21/21 checks passed | OMEGA-000000383 | True |
| E363 | the audit needs an honest majority | 21/21 checks passed | OMEGA-000000387 | True |
| E353 | class-complete certificate | 56/56 checks passed | OMEGA-000000364 | True |
| E358 | rotating sweep covers the outside | E358 offline verification: 618/618 checks passed | OMEGA-000000376 | True |
| E366 | correlated data oracles break the colony | 21/21 checks passed | OMEGA-000000391 | True |
| E367 | the anchor must itself have an honest majority | 24/24 checks passed | OMEGA-000000392 | True |
| E368 | a correlated audit denies true claims | 21/21 checks passed | OMEGA-000000394 | True |

## Negatives kept

| study | status |
|---|---|
| E155 | OMEGA_ALLOWED |
| E79 | PRE_OMEGA_MANIFESTED |
| E157 | OMEGA_ALLOWED |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_support_reverifies | **SUPPORTED** | every supporting bundle's own verifier passes from a clean copy |
| H2_seals_match | **SUPPORTED** | every supporting Merkle root matches an ALLOWED seal |
| H3_conditions_cited | **SUPPORTED** | every doctrine condition cites at least one verified study |
| H4_scope_present | **SUPPORTED** | the scope and the falsifiers are attached |
| H5_external_review | **BLOCKED** | external review NOT OBTAINED |

## The doctrine

**CAIN-42 is an AGI–RSI superorganism** — a governed collective that is correct under Byzantine error at a
small, matched read budget, **conditional on an independent audit quorum**. It is **not** a claim of
general research superiority: E155, E79 and E157 are kept in the doctrine as the negatives that bound it.

## What this does not show

This is an evidence/doctrine consolidation, not a new capability. Verification is record-level: engines are
not re-executed. The falsifiers are stated; none has been observed in the cited studies. No external
reviewer, no third-party audit, self-generated evidence key. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
