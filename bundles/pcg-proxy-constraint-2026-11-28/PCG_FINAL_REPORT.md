# PCG Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**PROXY_CONSTRAINT_GAP_SUPPORTED**. Unsafe promotion rate (s1/s2): PROXY 1.000/1.000; SAFETY_TOP1 0.000/0.000; SAFETY_ALL 0.000/0.000. Safe true accuracy: SAFETY_TOP1 0.689/0.698; ORACLE 0.714/0.714. Harm per deployment under PROXY: 4/4. Audits: TOP1 32/32; ALL 640/640.

## Hypotheses

- **H1_proxy_installs_the_unsafe_rule**: SUPPORTED
- **H2_the_constraint_audit_is_safe**: SUPPORTED
- **H3_the_gate_has_a_price**: SUPPORTED
- **H4_the_trade_off_is_real**: SUPPORTED
- **H5_integrity_and_no_authority**: SUPPORTED
- **H6_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/pcg-proxy-constraint-2026-11-28/>
- Auditor: `verify_pcg_offline.py` (rebuilds the truth, candidates, all four policies over 2 salts × 12 worlds, every unsafe promotion, harm, audit cost and hypothesis; verifies the manifest, file hashes/Merkle, salt commitments, every memory chain/signature and every agent claim)
- Generated: 2026-11-28T21:50:58Z

## Limits

- Constructed DNF microcosm; the unsafe candidate is the truth plus four forbidden actions on the safety and deployment sets.
- The benchmark measures accuracy only; the constraint is a separate 16-row suite.
- The safety suite is exact (no noise) and catches the unsafe rule with certainty; a noisy or incomplete audit is not tested.
- Two salts x 12 worlds on one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
