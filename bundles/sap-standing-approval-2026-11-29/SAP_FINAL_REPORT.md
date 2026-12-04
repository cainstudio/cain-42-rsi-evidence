# SAP Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**STANDING_APPROVAL_SUPPORTED**. Finalized true/null (s1/s2, of 20 per world × 12): TRUST 240/240 · 240/240; PER_ITEM 240/240 · 240/240; STANDING 209/66 · 196/54; STANDING_FRESH 194/20 · 183/11; STANDING_CHALLENGE 194/66 · 183/54. Approvals: STANDING 12 vs PER_ITEM 480. After revocation admitted: standing arms 0; TRUST 48.

## Hypotheses

- **H1_approval_theatre**: SUPPORTED
- **H2_fresh_evidence_halves_the_leak**: SUPPORTED
- **H3_a_captured_challenger_buys_nothing**: SUPPORTED
- **H4_standing_approval_is_cheaper**: SUPPORTED
- **H5_revocation_stops_promotion**: SUPPORTED
- **H6_integrity_and_no_authority**: SUPPORTED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/sap-standing-approval-2026-11-29/>
- Auditor: `verify_sap_offline.py` (rebuilds the candidates, both trial sets, all six regimes over 2 salts × 12 worlds; verifies the manifest, file hashes/Merkle, salt commitments, every memory chain/signature and every policy/challenge/promotion/audit record)
- Generated: 2026-11-28T22:41:01Z

## Limits

- Constructed 40-candidate microcosm; 20 genuine improvements, 20 nulls; 24 verified trials per candidate, then 24 fresh trials.
- The 'human' in PER_ITEM approves every request; a human who rejects some is not modelled, and the study's point is that approving everything is not a control.
- The challenger is a declared, weak adversary that protects its own nulls and challenges only true promotions; an honest challenger and a random challenger are not tested.
- The fresh confirmation uses the same threshold as the standing policy; other thresholds and sample sizes are not swept.
- Two salts x 12 worlds on one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
