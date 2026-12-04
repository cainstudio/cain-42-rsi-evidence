# E286 — Final report: verification strength removes false accepts

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: AUDIT_STRENGTH_SUPPORTED.** Holding the learner and every claim fixed, the audit size was varied.
A 20-row audit accepted **12** wrong rules; a 120-row or 160-row audit accepted **0**.
A **40-row boundary-focused audit also accepted 0**, at one third of the 120-row cost.

## Audit curve (primary salt, 144 claims across 3 panels)

| audit | false accepts | accepted correct | mean audit labels |
|---|---|---|---|
| r20 | 12 | 126/144 | 20 |
| r40 | 3 | 126/144 | 40 |
| r80 | 3 | 126/144 | 80 |
| r120 | 0 | 126/144 | 120 |
| r160 | 0 | 126/144 | 160 |
| b40 | 0 | 126/144 | 40 |
| full | 0 | 126/144 | 227 |

- Replication salt: all policies accepted **0** wrong rules; the boundary audit again matched the long random audits at 40 labels.
- The full remaining-row audit accepted exactly the correct claims (H3: 0 protocol violations across 288 claims).
- The 160-row audit kept **42/48** correct primary rules under ONE_RANDOM
  and **42/48** on replication; it lost none.

## The finding

A short audit is not a correctness proof, but audit strength can be bought cheaply **where the
candidate is most likely to be wrong**: rows on the candidate's boundary. The boundary audit matched
the 120- and 160-row random audits at 40 rows on this class. The 20-row audit's
12 false accepts and the 120-row audit's 0 are discordant in
12/0 pairs (one-sided p =
0.000244).

## Analysis correction (disclosed)

The first analysis computed the McNemar p-value in the opposite direction and returned 1.0,
producing a false NOT_SUPPORTED verdict. The correction recomputes the test in the stated
direction (r120 has fewer false accepts). **No raw row changed.** See `E286_ANALYSIS_CORRECTION.json`.

## Hypotheses
| Hypothesis | Verdict |
|---|---|
| H1_r160_no_false | **SUPPORTED** |
| H2_r120_beats_r20 | **SUPPORTED** |
| H3_full_protocol | **SUPPORTED** |
| H4_r160_keeps_true | **SUPPORTED** |
| H5_replication | **SUPPORTED** |
| H6_checkpoint_resume | **SUPPORTED** |
| H7_external_review | **BLOCKED** |

## Limits
- constructed worlds; one random liar and one boundary-targeted liar; not an optimal adversary
- 48 sealed worlds per salt; 288 learner runs; 2,016 audit decisions
- audit rows are drawn from rows not used for learning; the full audit covers every remaining row
- external reviewer NOT OBTAINED; same team wrote worlds, panels, learner and verifier
- no third-party audit; no model call; no API spend; not general intelligence
