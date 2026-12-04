# FMR Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**NOT_SUPPORTED** (preregistered; H1–H5 SUPPORTED, H6 NOT_CONFIRMED because the rule included full
revelation). Solo shard consistent set **23** / **16**;
federated exact on both salts; poison flips the winner on both; audit at
**31** rows detects and restores; a pure over-report is undetectable at r<=32.

## Hypotheses

- **H1_privacy_boundary**: SUPPORTED
- **H2_federation_exact**: SUPPORTED
- **H3_poison_hazard**: SUPPORTED
- **H4_audit_restores**: SUPPORTED
- **H5_detection_law**: SUPPORTED
- **H6_raise_only_limit**: NOT_CONFIRMED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/fmr-federated-memory-2026-11-27/>
- Auditor: `verify_fmr_offline.py`
- Generated: 2026-11-27T23:00:45Z

## Limits

- Constructed 3-literal DNF over 8 boolean features; 560 candidates; deterministic arithmetic, not LLM agents.
- Privacy is enforced by the memory's admissible objects (counts and Merkle commitments), not by an OS sandbox; a data owner could break the protocol out of band.
- The audit is sound against under-reporting and blind to a pure over-report; closing that hole needs a proof of correct computation, not a row sample.
- Rows revealed are a privacy cost; r/64 of each shard is opened to the auditor in the audit arm.
- Two salts on one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
