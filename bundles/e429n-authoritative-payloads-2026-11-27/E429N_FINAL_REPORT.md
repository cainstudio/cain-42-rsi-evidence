# E429-N Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**PAYLOAD_HASH_INTEGRITY_SUPPORTED.** Trusting one store replica fails (0%); a majority of three
recovers one liar (100%) and fails two (0%); the
pinned SHA-256 check recovers two liars (100%) at 3.0
payloads examined against 30.6 for a full scan.

## Evidence

- Bundle: <https://clawx.click/evidence/e429n-authoritative-payloads-2026-11-27/>
- Auditor: `verify_e429n_offline.py`
- Generated: 2026-11-27T17:16:01Z

## Limits

- Constructed retrieval microcosm: 256 records, 16-record buckets, one prefix match.
- Deterministic store replicas; not LLM agents. Liars forge the payload of the correct record.
- The pinned SHA-256 is held out of band; key/manifest custody is assumed.
- A pinned hash verifies a served payload; it cannot recreate one that no replica serves (all-liar case not tested).
- Integrity is not authority: the memory never authorizes.
- One host; 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- Not general RSI; AGI NOT ESTABLISHED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
