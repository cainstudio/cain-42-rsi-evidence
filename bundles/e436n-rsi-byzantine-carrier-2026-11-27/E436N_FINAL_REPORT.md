# E436-N Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**RSI_SURVIVES_BYZANTINE_CARRIER_SUPPORTED.** Honest curve [0.25, 0.5, 0.75, 1.0] (+75%); trusting a Byzantine carrier
[0.125, 0.25, 0.375, 0.5] (50% below honest); union+hash with one liar per axis [0.25, 0.5, 0.75, 1.0]; with two liars
per axis [0.25, 0.5, 0.75, 1.0]; no memory 0%. The retrieval trust operators preserve the RSI curve under a Byzantine
carrier.

## Evidence

- Bundle: <https://clawx.click/evidence/e436n-rsi-byzantine-carrier-2026-11-27/>
- Auditor: `verify_e436n_offline.py`
- Generated: 2026-11-27T18:44:54Z

## Limits

- Constructed retrieval microcosm: 24 classes, 6 new entries per generation, 3 tasks per class.
- Deterministic replicas; not LLM agents. The 'improvement' is a growing retrievable library, not a smarter procedure.
- A liar omits the entries of even classes and forges their payloads; honest replicas always exist.
- Union + pinned hash restores completeness and integrity, not authority.
- One host; 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- Not general RSI; AGI NOT ESTABLISHED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
