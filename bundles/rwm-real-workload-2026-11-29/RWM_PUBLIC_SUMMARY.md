# RWM — a real workload on the governed memory and the enforcement boundary

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `REAL_WORKLOAD_GOVERNED_MEMORY_SUPPORTED`.**

This is **not a constructed microcosm**. It reads the **last 8,000 real lines** of the live Traefik access log of this host (cainstudio.online / mcpgate.online / clawx.click) and writes each redacted record into one governed memory — **only with a single-use production JIT permit**.

| measure | value |
|---|---|
| real requests read | **8000** |
| admitted through a single-use permit | **7400** |
| denied | **600** (`JIT_PRINCIPAL_REVOKED=600`) |
| PII redactions | **8001** (IP hashes 8000, tokens 1, query 0, emails 0) |
| write latency p50 / p95 / p99 | **795.5 µs / 3751.4 µs / 7386.5 µs** |
| revoked mid-stream: fenced requests | **600** attempted, **0** written |
| resumed under a new principal | **3400** |
| memory chain | **7400** entries, valid **True**, replay refused **True**, tamper detected **True**, cross-tenant rows **0**, authority from memory refused **True** |
| real route queries | **500** with a signed grant; a tampered grant refused **True** |

**The enforcement boundary is real.** At request 4,000 the writer principal is revoked. The next **600** real requests are refused (`JIT_PRINCIPAL_REVOKED`) and produce **0 writes**. A new principal then resumes and **3400** records are admitted. The last consumed permit is replayed and refused (`ALREADY_CONSUMED`).

## What this is, and what it is not

It is **our own production traffic**: real requests, real bot scans, real paths. It is **not a customer's data** — no customer data was available or used, and the page says so. No raw address, host, path or token is published: IPs are salted hashes (the salt is destroyed; only its SHA-256 commitment is published), Host is reduced to a class, and the path to a route class.

## The law

**A governed memory is only governed if the write is gated.** The real run needed no new theory: it needed the existing boundary — one permit per write, a revocable principal, a chain that detects tampering, and a redactor that removes the PII before the record exists. The boundary stopped **600** writes mid-stream and the redactor caught a real IP-in-Host leak that a naive parser would have stored.

## Limits

Real traffic from one host, one window, one SQLite file; the live window rotates and is not reproducible byte-for-byte; the boundary is the production issuer on loopback, not a separate host; **no customer data, no customer claim**; external reviewer **NOT OBTAINED**; **not general RSI**.
