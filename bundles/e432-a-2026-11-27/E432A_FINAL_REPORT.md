# E432-A — Adaptive poisoning of a governed RSI memory

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Question
Four specialist agents own two primitives each and share one Ed25519-signed, SHA-256 hash-chained memory. Three generations build a research library (macros -> four-step compounds -> six-step compositions). An adaptive insider copies the honest top claim's behaviour and score, changes one primitive, and signs it. Does independent re-execution keep it out, and does the verified memory compound?

## Measured
- Verified memory admitted **0** poison claims and **0** false admissions.
- Trusted memory admitted **6** poison claims and **6** false admissions.
- Single-point audit: **0** false admissions. Two-attestation quorum: **0**.
- Sealed 6-step tasks, salt 1 — verified: **[4, 8, 10]**, isolated: **[0, 0, 0]**.
- Sealed 6-step tasks, salt 2 — verified: **[6, 6, 6]**, isolated: **[1, 1, 1]**.

## Verdict
**ADAPTIVE_POISON_REJECTED_UNDER_VERIFICATION**. A governed memory is a carrier of improvement, and an unverified carrier is part of the capability. Independent re-execution rejected every adaptive forgery: the false claim cannot reproduce the behaviour and cannot solve a development task the claimant listed. A trusted memory admitted one forged entry per generation. The verified memory improved sealed tasks from 4 to 10 on salt 1; the replication stayed flat at 6, so the capability result is bounded, not general RSI.

## Hypotheses
| hypothesis | verdict |
|---|---|
| H1_verified_integrity | SUPPORTED |
| H2_trusted_memory_admits_adaptive_poison | SUPPORTED |
| H3_single_point_audit_unsound | NOT_SUPPORTED |
| H4_two_attestation_quorum | SUPPORTED |
| H5_bounded_compounding | PARTIAL |
| H6_replication | PARTIAL |
| H7_governance | SUPPORTED |
| H8_external_review | BLOCKED |

## Limits
- Constructed value-algebra microcosm (8 primitives, 4 fields, 6 example points); deterministic arithmetic, not LLM agents.
- 0 model calls; real OS worker and verifier processes; one host; two committed salts.
- The insider is a designed near-miss adversary (one primitive changed, honest behaviour and score copied); not an optimal adversary.
- The single-point audit rejected every forgery in this sample; that is not a guarantee of soundness.
- Capability improved on salt 1 (4 -> 8 -> 10 of 24) but stayed flat on salt 2 (6 -> 6 -> 6). No general RSI claim.
- Admission is recomputation on the study's declared development tasks; a deployment needs an independent verifier source.
- External reviewer NOT OBTAINED; no third-party audit; not general RSI, not AGI.

## Evidence
- `E432A_RUN_REPORT.json`, `E432A_MEMORY.jsonl`, `E432A_SEALED.json`, `E432A_SALTS.json`
- standalone verifier `verify_e432a_offline.py` (imports no CAIN code)
- manifest `E432A_EVIDENCE_MANIFEST.json`
