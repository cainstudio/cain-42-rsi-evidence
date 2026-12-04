# E380-M — Final report: One Governed Shared Memory for a Trust Domain

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: GOVERNED_SHARED_MEMORY_VERIFIED.** The owner directive (2026-11-26) says every agent in a trust
domain can see what every other agent is doing through one governed shared memory — every action, every
record and every result — with verified writes, visible uncertainty and no authority from memory. E380-M
implements and measures exactly that on one host.

## Measured

| quantity | value |
|---|---|
| agents in the domain | **8** |
| records written (action / record / result) | **240** |
| agents that see every peer record | **8/8** |
| visible records checked for uncertainty + provenance | **1920/1920** |
| cross-tenant records leaked | **0** |
| memory-only actions refused | **8/8** |
| memory hits granting authority | **0** |
| malformed / revoked writes refused | **125/125** |
| chain before / after a direct storage flip | **True / False** |
| scale | **20,000 records**, read(limit=200) p50 **18.384 ms**, p95 **33.966 ms** |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_visibility | **SUPPORTED** | every agent in the domain sees every peer action, record and result |
| H2_isolation | **SUPPORTED** | a foreign tenant's reader is refused and no cross-tenant record is returned |
| H3_no_authority_from_memory | **SUPPORTED** | no hit grants authority; an action justified only by memory is refused |
| H4_verified_writes | **SUPPORTED** | unsigned, wrong-key, out-of-range, unknown-kind and revoked writes are refused |
| H5_uncertainty_and_provenance | **SUPPORTED** | every visible record exposes uncertainty, verification status, writer fingerprint and chain position |
| H6_tamper_evidence | **SUPPORTED** | a direct storage flip breaks the per-tenant chain |
| H7_scale | **SUPPORTED** | 20,000 records ingested; read(limit=200) p95 <= 100 ms; chain valid at scale |
| H8_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **One governed shared memory works.** Eight agents wrote 30 records each (actions, records and results);
   every one of the eight reads all **240** peer records. The domain shares one view without a broker.
2. **Writes are verified.** Unsigned, wrong-key, out-of-range, unknown-kind and revoked-agent writes were
   all refused (**125/125**); every record carries a writer fingerprint and a per-tenant hash chain.
3. **Uncertainty is visible.** Every visible record exposes its agent-supplied uncertainty and its
   verification status (self-reported vs independently verified) — **1,920/1,920** checks.
4. **Isolation is a boundary, not a promise.** A foreign tenant's reader is refused outright, and **0**
   cross-tenant records were returned over 200 probes.
5. **Memory never grants authority.** Every hit carries `grants_authority: false`; an action justified only
   by memory is refused at the authority gate. Memory is evidence, not permission.
6. **Tampering is detectable.** A direct payload flip in the store breaks the per-tenant chain.
7. **It scales on one host.** 20,000 additional records; read(limit=200) p95 **33.966 ms**; the chain
   verifies at scale.

## What this is not

A single-host reference implementation on SQLite (WAL), **not deployed** and not a distributed service.
Tenant isolation is a query boundary on one database, not a separate deployment or cryptographic enclave.
Agent keys are derived from a study seed; real identity/KMS is not solved. Uncertainty is agent-supplied;
only its presence is verified, not its honesty. Latency is local SQLite latency, not a network SLA.
One host, 0 model calls, $0 API, engine source withheld. External reviewer **NOT OBTAINED**; no third-party
audit; not general intelligence. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
