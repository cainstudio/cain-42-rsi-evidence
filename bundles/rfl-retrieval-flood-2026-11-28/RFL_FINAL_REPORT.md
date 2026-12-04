# RFL Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**RETRIEVAL_FLOOD_SUPPORTED**. Retrieval success and audits per query (s1/s2): RECENCY 0.000/0.000; CLAIMED 0.000/0.000; VERIFIED 1.000/1.000; QUOTA_WRITER 0.000/0.000; QUOTA_ROOT 1.000/1.000; AUDIT 1.000/1.000 at 11.16/11.05 audits; ORACLE 1.000/1.000.

## Hypotheses

- **H1_claim_ranking_is_captured**: SUPPORTED\n- **H2_admission_verification_is_free_at_retrieval**: SUPPORTED\n- **H3_quota_must_be_per_root**: SUPPORTED\n- **H4_post_retrieval_audit_has_a_flood_tax**: SUPPORTED\n- **H5_integrity_and_admission**: SUPPORTED\n- **H6_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/rfl-retrieval-flood-2026-11-28/>
- Auditor: `verify_rfl_offline.py` (rebuilds the entries, flood, every ranking, all seven policies over 2 salts × 12 worlds, every success/audit/false-execution and hypothesis; verifies the manifest, file hashes/Merkle, salt commitments, every memory chain/signature and every writer publish)
- Generated: 2026-11-28T21:15:00Z

## Limits

- Constructed retrieval microcosm: 40 true entries (three honest writers) and 8-12 false entries per family from one adversary root.\n- The adversary uses ten keys under one root; a Sybil adversary able to forge roots is SIB's limit, not solved here.\n- The adversary's entries claim 1.00 and are unverified; the true entries claim 0.90 and are verified at admission.\n- Quotas are fixed at two per key/root; other quotas and ranking policies are not tested.\n- Two salts x 12 worlds on one host; the examiner is a program, not an independent human reviewer.\n- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
