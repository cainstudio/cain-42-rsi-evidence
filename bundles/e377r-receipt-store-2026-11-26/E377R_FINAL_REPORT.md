# E377-R Final Report — Receipt Store and Duplicate Audit

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Question

Can a receipt store show what the quorum received when a crashed leader and its reclaimer anchor the
same batch, and can every stored receipt be fetched by digest or by quorum sequence?

## Result

**RECEIPT_STORE_DUPLICATE_AUDIT_SUPPORTED.** A leader was killed after storing the receipt for batch 1 and before writing the
queue results. A survivor reclaimed the batch and re-anchored the **same digest**. The store holds
**two done attempts for that one digest** — sequences **813684 / 813691** — both receipts NOTARIZED,
with the second batch anchored once. The crash arm accepted 8 lifts under 2 roots with 8/8 proofs and
a valid chain; the healthy arm anchored 2 roots with one attempt each. Every stored receipt is
retrievable by its sequence.

## The honest finding

The quorum **does not deduplicate by digest across these submissions**: the same digest received a
second sequence. The safety property is not "the quorum anchors once"; it is "a second submission is
the **same commitment**" (same Merkle root), which is what the store proves. A duplicate network call
is real and is now visible.

## Hypotheses

- **H1_duplicate_submission** — SUPPORTED
- **H2_duplicate_receipts_agree** — SUPPORTED
- **H3_store_retrieval** — SUPPORTED
- **H4_no_second_commitment** — SUPPORTED
- **H5_healthy_single_attempt** — SUPPORTED
- **H6_receipts_offline** — SUPPORTED
- **H7_external_review** — BLOCKED

## Honest limits

- Live study: the QaaS cluster was reachable at run time; receipts verify offline.
- Two OS processes plus leader harnesses on one host share one SQLite file (WAL); not a multi-host or network lease.
- The receipt store records what this host sent and received; a receipt is evidence of the quorum's answer for that digest, not of the submitter's identity.
- A duplicate submission of the same digest may return the same or a new sequence; the study reports which and proves no second commitment.
- The anchor is a study anchor on cain-mr-03 (quarantined for customer anchoring), not a customer safety claim.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

## Evidence

- Bundle: <https://clawx.click/evidence/e377r-receipt-store-2026-11-26/>
- Verifier: `verify_e377r_offline.py`
- Generated: 2026-11-26T17:06:17Z
