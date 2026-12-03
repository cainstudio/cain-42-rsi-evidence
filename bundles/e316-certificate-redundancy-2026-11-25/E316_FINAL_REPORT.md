# E316 — Final report: certificate redundancy

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Corrected preregistered verdict: CERTIFICATE_REDUNDANCY_SUPPORTED.** E312 priced the attack on one certificate:
forgery costs the contamination m, denial costs one lie, and an audit quorum doubles the
forgery price without touching denial. E316 prices the **dual defence**: issue k independent
certificates for the same rule and audit one at random.

| k certificates | denial with 1 lie | denial at budget k | forgery at the cheapest m | defender's mean rows |
|---|---|---|---|---|
| 1 | **100.0%** | 100.0% | 100.0% | 17.7 |
| 2 | **49.6%** | 100.0% | 49.7% | 34.4 |
| 4 | **24.4%** | 100.0% | 24.7% | 67.6 |

At one lie, denial falls from **100.0%** to **49.6%** (k=2) and **24.4%**
(k=4) — about 1/k. To guarantee denial the attacker needs **k** lies (at budget k-1 denial is
49.6% and 74.5%). To forge at the cheapest contamination it must buy the
certificate the verifier happens to pick: **49.7%** at k=2 and **24.7%** at
k=4; below that budget, **0.0%** and **0.0%**. The defender pays
**3.83x** the verification rows.

## The price table

| defence | forgery price | denial price | defender cost |
|---|---|---|---|
| one certificate (E312) | m ≈ 3.71 | **1** | 1x |
| 2-of-3 audit quorum (E312) | **2m ≈ 7.42** | 1 | 3x |
| k certificates, one audited (E316) | m, success 1/k | **k** (guarantee) | kx |

The two defences raise opposite prices. An audit quorum makes forgery expensive; certificate
redundancy makes denial expensive. Neither is free.

## Analysis correction (published)

The first pass computed H4 with a **single global budget** (the mean of each set's min m)
instead of each set's own min m. That reported k=2 forgery as 26.9%
against a 50% target and returned H4 NOT_SUPPORTED. The corrected per-set statistic, from the
same raw rows, is **49.7%** (k=2) and **24.7%** (k=4); below min m it is
**0.0%** and **0.0%**. No raw row changed; the full correction is in
`E316_ANALYSIS_CORRECTION.json`. The corrected verdict is **CERTIFICATE_REDUNDANCY_SUPPORTED**; the as-shipped H4 remains
visible in the run report for audit.

## Hypotheses (corrected)

| Hypothesis | Verdict |
|---|---|
| H1 single-certificate denial | SUPPORTED |
| H2 redundancy divides denial | SUPPORTED |
| H3 denial guarantee costs k | SUPPORTED |
| H4 forgery price divided by k | **SUPPORTED (corrected)** |
| H5 defender cost | SUPPORTED |
| H6 replication | SUPPORTED |
| H7 external review | BLOCKED |

## Evidence

Signed bundle `e316-certificate-redundancy-2026-11-25` · standalone verifier
`verify_e316_offline.py` · tamper suite · SHA-256 claim chain over all 48 rows · OMEGA seal.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
