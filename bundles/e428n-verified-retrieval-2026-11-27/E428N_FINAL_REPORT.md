# E428-N Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**RETRIEVAL_INTEGRITY_AUDIT_SUPPORTED.** Trusting a substituted payload fails (0%); auditing it
against the signed store recovers (100%); union without an audit does not
(0%); union plus audit recovers under three liars
(100%) at 9.3 candidates examined against
108.8 for a full scan.

## Evidence

- Bundle: <https://clawx.click/evidence/e428n-verified-retrieval-2026-11-27/>
- Auditor: `verify_e428n_offline.py`
- Generated: 2026-11-27T17:07:08Z

## Limits

- Constructed retrieval microcosm: 256 records, 16-record buckets, a 8-bit prefix filter and a 4-bit answer.
- Deterministic replicas; not LLM agents. A liar forges the payload of the correct id, keeping the prefix.
- The signed store is the integrity oracle; a deployment needs a trusted signature/hash path.
- Union restores completeness, audit restores integrity; neither restores authority.
- One host; 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- Not general RSI; AGI NOT ESTABLISHED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
