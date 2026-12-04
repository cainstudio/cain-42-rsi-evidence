# E384-F — Final report: Durable Federated Governed Memory

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: DURABLE_FEDERATED_MEMORY_SUPPORTED.** E382-F proved the federated boundary in memory; E383-M made a single domain durable. E384-F combines them: 16 signed, hash-chained records over two domains, a scoped A→B grant, three restarts, then revocation and another restart, a replayed nonce, forged/expired/wrong grants, a cross-domain write and a direct tamper. SQLite WAL `synchronous=FULL`; two salts; 0 model calls.

## Measured checks

| check | result |
|---|---|
| records after 3 restarts | **[16, 16, 16, 16]** (16 each), both chains valid |
| scoped grant persists | **10/10** A records still visible to B |
| revocation persists | **0** after revoke + restart |
| replayed nonce after restart | **refused** (`NONCE_REPLAY`) |
| cross-domain write | **refused** (`CROSS_DOMAIN_WRITE`) |
| forged / expired / wrong-grantee | **0** each |
| direct tamper | **detected**; restore clean |
| every hit | `grants_authority:false`, `executable:false` |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_records_survive_restart | **SUPPORTED** | after 3 restarts: 16 records, both chains valid, sequence contiguous |
| H2_grant_survives_restart | **SUPPORTED** | the scoped A-to-B grant still exposes 10/10 A records after restart |
| H3_revocation_survives_restart | **SUPPORTED** | after revocation and a restart, B sees 0 A records |
| H4_replay_refused_after_restart | **SUPPORTED** | a nonce used before the restart is refused after it |
| H5_cross_write_refused | **SUPPORTED** | cross-domain writes are refused |
| H6_grant_failures_and_tamper | **SUPPORTED** | forged/expired/wrong-grantee grants expose 0; a direct flip is detected and the restore is clean |
| H7_no_authority | **SUPPORTED** | every hit is non-authorizing |
| H8_external_review | **BLOCKED** | external review NOT OBTAINED |

## The finding

**The federated boundary survives restart.** Records, the scoped grant, the revocation and the nonce
replay protection are durable across three restarts. A grant remains a read scope, not a trust
transfer; a revoked grant stays revoked; a replayed nonce is refused; and memory never authorizes.

## What this does not show

Constructed agents and records on one host; SQLite WAL `synchronous=FULL`; a grant is a read scope,
not a trust transfer; tamper is detected on read, not prevented; two domains in one store, not a
distributed multi-host guarantee; 0 model calls; engine source withheld; external reviewer **NOT OBTAINED**.

## Namespace (D0)

First written as E384-M; a concurrent session claimed E384-M ("effect–intent reconciliation") and
overwrote the namespace while the first launch was importing. That launch produced no result from this
design. E384-F was re-created with fresh salts; E384-M and its artifacts are untouched.
