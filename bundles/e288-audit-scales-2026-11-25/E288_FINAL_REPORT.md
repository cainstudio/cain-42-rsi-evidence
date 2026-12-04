# E288 — Final report: boundary audits do not scale to a guarantee

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** The boundary audit cut false accepts sharply as the
grammar grew, but a fixed 240-row boundary audit still missed **3** wrong rules on the 10/3/4
grammar. Only the full remaining-row audit was exact in every cell.

## False accepts by grammar

| grammar | primary r20 | primary b80 | primary b240 | primary full | repl r20 | repl b240 |
|---|---|---|---|---|---|---|
| 8/3/3 | 3 | 0 | 0 | 0 | 3 | 0 |
| 9/4/3 | 6 | 0 | 0 | 0 | 0 | 0 |
| 10/3/4 | 6 | 0 | 3 | 0 | 6 | 0 |

- The 80-row boundary audit accepted **0** wrong rules on both salts — but so did the 240-row
  audit everywhere except primary grammar C, where it accepted **3**. Different audit samples,
  different misses: a fixed boundary sample is a **sample**, not a proof.
- H2 is supported: across all primary grammars the 80-row boundary audit cut
  **15** r20 false accepts to **0**
  (0/15 discordant, one-sided p = 3.05e-05).
- H3 and H4 are supported: the 240-row audit kept every correct claim (69/69, 60/60, 60/60
  per grammar) and had 0 false accepts on the replication salt.
- **H1 failed**: 3 false accepts across 432 claims.

## The finding

Audit strength is real, but a fixed-size audit is not a correctness proof at any size tested.
The E286 40-row result did not generalise to a zero-false guarantee on larger grammars; a longer
boundary sample also missed. The exact policy is the full remaining-row audit (471–981 rows here),
or a verifier that reasons about the surviving hypothesis space rather than sampling rows.
This independently reproduces the E287 blind-spot warning.

## Deviation (disclosed)

D1: the first launch crashed in analysis because the audit module carried E286's policy list and
did not collect `b240`; zero results were retained. The policy set was fixed, `bN` boundary
selection generalised, and the freeze amended **before** the re-run. Design, hypotheses,
thresholds, salts and world counts unchanged (`E288_DEVIATIONS.json`).

## Hypotheses
| Hypothesis | Verdict |
|---|---|
| H1_b240_no_false | **NOT_SUPPORTED** |
| H2_boundary_scales | **SUPPORTED** |
| H3_b240_keeps_true | **SUPPORTED** |
| H4_replication | **SUPPORTED** |
| H5_checkpoint_resume | **SUPPORTED** |
| H6_external_review | **BLOCKED** |

## Limits
- constructed worlds; three grammar classes; one random liar and one boundary-targeted liar
- 24 worlds per grammar per salt; 432 learner runs; 3,024 audit decisions
- audit rows are unobserved rows; the full audit is exact; the boundary audit is a heuristic
- external reviewer NOT OBTAINED; same team wrote worlds, panels, learner and verifier
- no third-party audit; no model call; no API spend; not general intelligence
