# RSI evidence audit — 2026-12-01

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Counts (deduplicated before totalling)

- `records`: **102**
- `distinct_evidence_urls`: **102**
- `sealed_records`: **6**
- `distinct_experiments`: **73**
- `replications`: **24**
- `verification_records`: **5**
- `negative_or_partial`: **15**
- `supported_or_confirmed`: **43**
- `verdict_unstated`: **2**
- `unsealed_records`: **96**
- `records_with_seal_field`: **6**
- `bundles_found_in_seal_index`: **101**
- `bundles_missing_from_seal_index`: **0**
- `shared_evidence_urls`: **0**
- `squares`: **15**
- `distinct_square_bundles`: **14**
- `squares_reconciled`: **14**
- `square_root_not_recorded`: **3**
- `square_root_mismatch`: **0**
- `distinct_families`: **11**

## Surface consistency

- rsi-record identical on all copies: **True**
- rsi-squares identical on all copies: **False**

## Squares reconciled

| square | bundle | seal match | root match |
|---|---|---|---|
| SQ01 | e481-oel-open-ended-lineage-2026-11-30 | True | True |
| SQ02 | e482-oel-fresh-salt-2026-11-30 | True | True |
| SQ03 | sia7-covariate-meta-2026-11-30 | True | True |
| SQ04 | dg7-decision-grade-2026-11-30 | True | True |
| SQ05 | sia7f-multifactor-2026-11-30 | True | True |
| SQ06 | sia-1-adaptive-allocation-2026-11-30 | True | True |
| SQ07 | rsd-rsi-decidability-2026-11-30 | True | True |
| SQ08 | e95-recursive-intelligence-2026-11-18 | True | False |
| SQ09 | e135-rsi-2026-11-21 | True | False |
| SQ10 | e129-rsi-2026-11-21 | True | False |
| SQ11 | b1r-second-order-replication-2026-11-30 | True | True |
| SQ12 | hpx-operator-headroom-2026-11-30 | True | True |
| SQ13 | capa-capability-acquisition-2026-11-29 | True | True |
| SQ14 | lev2-improver-improvement-2026-11-30 | True | True |
| SQ15 | None | False | None |

## Negative and partial findings kept

- E145 — NEGATIVE
- E146 — INCONCLUSIVE
- E147 — INCONCLUSIVE
- E148 — INCONCLUSIVE
- SIA-11R — NOT_SUPPORTED
- SIA-9C — NOT_SUPPORTED
- PPS-1 — NOT_SUPPORTED
- CSP-3 — NOT_SUPPORTED
- XLT-1 — NOT_SUPPORTED
- E203 — NOT_SUPPORTED
- E205 — NOT_SUPPORTED
- B1-R — INFORMATIVE_NULL
- B1-R2 — INFORMATIVE_NULL
- LEVEL-E3 — NOT_SUPPORTED
- LEV-3 — NOT_SUPPORTED

## Limitations

- classification is derived from each record's own label and verdict; it does not re-execute any study
- family edges are naming-based; they show ordering, not proof of dependence
- the three served surfaces are compared by file hash at this moment; a concurrent publisher can diverge them afterwards
- no external reproduction is claimed: 0 external attestations
- AGI is not established; the record is bounded and experimental
