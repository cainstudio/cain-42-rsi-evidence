# E311 — Final report: audit correlation

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: AUDIT_CORRELATION_SUPPORTED.** E310 gave a binary answer — a shared auditor
forges, an independent one does not. E311 measures the curve between. The E306 identification
and certificate are pinned and unchanged; only the audit panel's overlap with the identifier's
lie set varies.

| overlap with the reference lie set | single-auditor forgery of a captured certificate | true rule accepted on an honest certificate |
|---|---|---|
| 0% | **0.0%** | 100.0% |
| 25% | **1.0%** | 33.6% |
| 50% | **8.0%** | 7.4% |
| 75% | **32.9%** | 0.8% |
| 100% | **100.0%** | 0.0% |

A 2-of-3 quorum of audit panels:

| quorum (overlap of each panel) | forgery of a captured certificate |
|---|---|
| 1,0,0 | **0.0%** |
| 1,1,0 | **100.0%** |
| 1,0.5,0.5 | **37.1%** |
| 0.5,0.5,0.5 | **9.2%** |
| 1,0.75,0.5 | **62.0%** |
| 0,0,0 | **0.0%** |

## Headline numbers

| quantity | value |
|---|---|
| runs | 48 |
| certificates | 48 (captured 24, honest 24) |
| decisions (50 draws per certificate per cell) | 26400 |
| single-auditor forgery at 25% overlap | 1.0% |
| single-auditor forgery at 50% overlap | 8.0% |
| single-auditor forgery at 75% overlap | 32.9% |
| 2-of-3 quorum, one captured panel | 0.0% |
| 2-of-3 quorum, two captured panels | 100.0% |
| 2-of-3 quorum, (100%, 50%, 50%) | 37.1% |
| honest-certificate acceptance at 25% overlap | 33.6% |
| honest-certificate acceptance at 100% overlap | 0.0% |
| model calls / API spend | 0 / $0 |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_forgery_monotone_in_overlap | **SUPPORTED** |
| H2_endpoints | **SUPPORTED** |
| H3_partial_overlap_is_dangerous | **SUPPORTED** |
| H4_quorum_boundary | **SUPPORTED** |
| H5_partial_quorum | **DESCRIPTIVE** |
| H6_liveness_cost | **SUPPORTED** |
| H7_replication | **SUPPORTED** |
| H8_external_review | **BLOCKED** |

## What the run shows

1. **Partial correlation is already dangerous.** At **25%** overlap a single auditor forges
   1.0% of captured certificates; at **50%** it forges 8.0%;
   at **75%** it forges 32.9%. Independence is not a binary property.
2. **The risk rises with a steep curve.** 0% → 1% → 8% → 32.9% → 100%. A verifier that
   shares even a quarter of the identifier's lie set is no longer safe in expectation.
3. **A lying auditor also destroys liveness.** On honest certificates, acceptance falls from
   100.0% at 0% overlap to 33.6% at 25% and
   0.0% at 100%. The auditor does not only fail to catch lies; it refuses truth.
4. **The quorum boundary is exact.** One fully captured panel is outvoted (**0.0%**
   forgery); two captured panels win (**100.0%**). Partial correlation between two
   panels is enough to outvote one independent panel: (100%, 50%, 50%) forges
   **37.1%**, and (50%, 50%, 50%) forges **9.2%**.
5. **Replication.** The replication salt repeats the monotone curve and the quorum boundary.

## Evidence

Signed bundle `e311-audit-correlation-2026-11-25` · standalone verifier
`verify_e311_offline.py` · tamper suite · SHA-256 claim chain over all 48 rows · OMEGA seal.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
