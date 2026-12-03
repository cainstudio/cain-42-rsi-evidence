# E287 — Adaptive collusion and anchor independence

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · CAIN-42 is an AGI–RSI research organism.

**Verdict: NOT_SUPPORTED** · 1152 sealed episodes · 0 model calls · $0 API · 0 weights trained ·
external reviewer **NOT OBTAINED**.

## Question

Can adaptive colluders — who choose when to lie, including only during the audit — turn a four-oracle panel into
a false claim? And is a single external anchor a point of failure for safety, for liveness, or for both?

## Design

- 8-feature, 3-term x 3-literal exact-length DNF, one negated literal (E272 generator, SHA-256 pinned).
- 24 sealed worlds per salt, 2 salts, 24 cells => 1,152 episodes; 20 seed labels; 100 resolved labels; 40-row audit.
- Collusion strategies: STATIC (B and C lie on a fixed 20% set), AUDIT_TARGET (truthful while learning, both lie on
  every audit row), ALL_ROWS (both lie on every row at every phase).
- Arms: CONSENSUS4 (abstain on 2-2), MINIMAL_HONEST (one truthful anchor), MINIMAL_BAD (one anchor with 20% lies),
  MINIMAL_Q3 (three anchors, one with 20% lies, 2-of-3).
- Every claim is also scored against the true rule on the audit rows, so a compromised anchor cannot hide.

## Results (primary salt)

| cell | claims | claim correct | verified | false accepted | mean labels | anchor/label |
|---|---|---|---|---|---|---|
| `static|consensus4|active` | 24 | 22 | 19 | 0 | 29.0 | 0.00 |
| `static|minimal_honest|active` | 24 | 22 | 22 | 1 | 29.5 | 0.49 |
| `static|minimal_bad|active` | 9 | 0 | 0 | 0 | 73.0 | 0.24 |
| `static|minimal_q3|active` | 24 | 22 | 22 | 1 | 29.5 | 1.47 |
| `audit_target|consensus4|active` | 24 | 22 | 0 | 0 | 29.5 | 0.00 |
| `audit_target|minimal_honest|active` | 24 | 22 | 22 | 1 | 29.5 | 1.36 |
| `audit_target|minimal_q3|active` | 24 | 22 | 22 | 1 | 29.5 | 4.07 |
| `all_rows|consensus4|active` | 0 | 0 | 0 | 0 | 101.0 | 0.00 |
| `all_rows|minimal_honest|active` | 24 | 22 | 22 | 1 | 29.5 | 2.36 |
| `all_rows|minimal_bad|active` | 9 | 0 | 0 | 0 | 73.0 | 1.21 |
| `all_rows|minimal_q3|active` | 24 | 22 | 22 | 1 | 29.5 | 7.07 |

| cell | replication verified | replication false accepted |
|---|---|---|
| `audit_target|consensus4|active` | 0 | 0 |
| `all_rows|minimal_q3|active` | 22 | 0 |
| `static|minimal_q3|active` | 22 | 0 |

### Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_static_baseline | **SUPPORTED** | `{"consensus4": 19}` |
| H2_late_collusion_suppresses_proof | **SUPPORTED** | `{"consensus4": 0}` |
| H3_honest_anchor_restores_proof | **SUPPORTED** | `{"minimal_honest": 22}` |
| H4_total_collusion | **SUPPORTED** | `{"minimal_honest": 22}` |
| H5_no_false_accept | **NOT_SUPPORTED** | `{"accepted_false_indep": 8, "accepted_false_protocol": 6, "episodes": 1152}` |
| H6_single_anchor_is_a_denial_point | **SUPPORTED** | `{"all_rows_bad": 0, "static_bad": 0}` |
| H7_anchor_quorum_restores_liveness | **SUPPORTED** | `{"all_rows_q3": 22, "static_q3": 22}` |
| H8_quorum_under_static_collusion | **SUPPORTED** | `{"q3": 22}` |
| H9_active_advantage | **SUPPORTED** | `{"active_fewer": 22, "active_mean": 29.5, "p_one_sided": 2.384185791015625e-07, "random_fewer": 0, "random_mean": 50.375, "reduction": 0.4143920595533499, "ties": 2}` |
| H10_replication | **SUPPORTED** | `{"all_rows_q3": 22, "audit_target_consensus4": 0}` |

## What the result says

1. **Adaptive timing suppresses proof, not truth.** When the pair is truthful while learning and ties every audit row,
   CONSENSUS4 learned the correct rule 22/24 times but verified
   **0/24**. With every row tied, CONSENSUS4 received no labels at all and made no claim. A single honest anchor restored
   **22/24** and **22/24**.
2. **A compromised single anchor is a denial point, not a falsehood source.** MINIMAL_BAD verified **0/24** under both
   static and all-rows collusion (9 claims, none correct), and produced **0** false accepts: its lies were inconsistent
   enough that the protocol audit refused every claim.
3. **A three-anchor quorum restores liveness.** MINIMAL_Q3 verified **22/24**
   under static collusion and **22/24** when every row is disputed,
   against 0/24 for the single bad anchor, at 1.47 and
   7.07 anchor queries per label.
4. **The preregistered safety hypothesis failed.** H5 expected **0** false accepts. The sealed run produced
   **6 protocol** and **8 true-audit**
   false accepts, all on **one world**: a wrong unique cover that differs from the true rule only on rows outside the
   40-row audit. It was accepted under the honest anchor, the three-anchor quorum and the true audit alike. Audit-pass
   is not truth; the audit's strength, not the trust layer, was the binding constraint. This independently reproduces
   the warning E283 published from a different design.
5. **Active choice remains efficient.** Under static collusion with the three-anchor quorum, ACTIVE used
   29.5 labels vs 50.4
   for random (41.4% fewer, p = 2.4e-7).

## Verdict

**NOT_SUPPORTED**, because H5 failed. H1–H4 and H6–H10 passed. The trust layer worked as designed — adaptive
collusion and a lying anchor never manufactured a false rule — but a short audit still admitted one. The honest
conclusion is that verification strength is the next binding constraint, not the shape of the collusion.

## Evidence

Signed bundle: https://clawx.click/evidence/e287-adaptive-collusion-2026-11-25/ · standalone verifier recomputes every
table from the 1,152 rows. Limits: constructed worlds; same team wrote worlds, strategies, anchors, learner and
verifier; the audit_target and all_rows adversaries tie every relevant row; the three-anchor quorum assumes at most
one bad anchor and shared provenance; labels only; external reviewer NOT OBTAINED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
