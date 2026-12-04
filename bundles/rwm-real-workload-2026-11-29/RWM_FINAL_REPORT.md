# RWM Final Report — a real workload

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**REAL_WORKLOAD_GOVERNED_MEMORY_SUPPORTED** on **8000** real requests. Admitted **7400** through single-use production permits, denied **600**. On revocation, **600** fenced requests produced **0** writes; **3400** resumed under a new principal. Latency p95 **3751.4 µs**. Memory: **7400** entries, chain valid, replay refused, tamper detected, no cross-tenant rows, no authority from memory. **500** real route queries answered only with a signed grant.

## Hypotheses

- **H1_real_window_ingested**: SUPPORTED
- **H2_pii_never_stored**: SUPPORTED
- **H3_fence_stops_writes**: SUPPORTED
- **H4_memory_integrity**: SUPPORTED
- **H5_real_latency**: SUPPORTED
- **H6_queries_need_a_grant**: SUPPORTED
- **H7_external_review**: BLOCKED

## Source

- `/etc/traefik/logs/access.log` — last 8000 lines, 8000 parsed
- first `2026-11-28T22:21:13.507899141Z` · last `2026-11-28T23:06:12.38123765Z`
- **Our own traffic, not a customer's data.**

## Evidence

- Bundle: <https://clawx.click/evidence/rwm-real-workload-2026-11-29/>
- Auditor: `verify_rwm_offline.py` — re-verifies the rows, the window root, the fence, every memory entry/signature, the redaction contract, and every hypothesis
- Generated: 2026-11-28T23:10:58Z

## Limits

- This is OUR OWN production traffic (three sites), not a customer's data. No customer data was available or used; the run is real, the provenance is ours.
- The window is the last 8,000 lines of a live log at run time; the log rotates and the window is not reproducible byte-for-byte, but the window root and rows are bound in the bundle.
- The redaction salt is destroyed after the run; only its SHA-256 commitment is published, so IP hashes cannot be reversed from the bundle.
- The enforcement boundary is the production JIT issuer on loopback, not a separate network hop or a third-party gate.
- One host, one SQLite file, one 30-second permit TTL.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
