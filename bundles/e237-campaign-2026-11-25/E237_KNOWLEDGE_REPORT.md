# E237 — Knowledge report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## What E237 stores

E237's persistent state is a **provenance journal**, not a knowledge graph. Every episode commit is an immutable row bound into a SHA-256 chain:

```
hash_k = SHA256( hash_{k-1} || episode_id || SHA256(payload) )
```

Each payload carries what was learned (macro library, development solutions, acceptance flag), what was measured (sealed witnesses and counts), and the budget used. A resumed process reads only committed payloads and the revealed salt, so the state is reproducible.

## What the knowledge system does well

| Requirement | E237 |
|---|---|
| Provenance | every effect has an episode id, a payload hash and a chained position |
| Immutability | append-only; a changed row or payload fails the chain / payload check |
| Restart persistence | SQLite WAL + `synchronous=FULL`; identical state after SIGKILL |
| Exactly-once | primary-key idempotency inside a transaction |
| Separation of evidence classes | raw task records vs sealed witnesses vs controls vs exploratory arms are separate fields |
| Poison resistance | not applicable in this campaign; no external knowledge is ingested |
| Authority separation | knowledge never authorizes; every effect still needs an MCPGate ALLOW + permit |

## What E237 does **not** implement

- No semantic graph, concept relations, preconditions, confidence, contradiction sets or consolidation.
- No retrieval scoring, no vector index and no memory-injection quarantine.
- No revalidation queue and no versioned knowledge items.
- No cross-campaign knowledge store: each campaign has its own store file.
- No protection against a writer who deletes the last row(s); the chain detects modification but truncation is detectable only against the published head.

These are real gaps. AETHER-33 and the E157 memory firewall cover parts of them, but **E237 does not claim they are integrated**. E233's capability matrix still lists `PERSISTENT_MEMORY: PARTIAL` and `INTEGRATED_12_SYSTEM_ORGANISM: ABSENT`.

## Evidence that memory helped (and did not)

- **Restart:** the sealed capability was unchanged (A 25/48, B 10/48, B-scratch 13/48), so the store preserved capability exactly. That is retention across a process boundary, not learning.
- **Cross-family carry-over (exploratory):** B starting from A's library solved **10/48** vs **13/48** from primitives. This is **negative transfer**, reported rather than hidden.
- **Inherited evidence:** E157 found memory M2–M5 about −0.04 vs M0; E169/E236 test stronger variants. No CAIN memory component has yet shown a compute-matched held-out gain outside constructed retrieval.

## Next knowledge experiment

A typed knowledge item store with admission-only-after-dev-validation, contradiction preservation, and a revalidation queue, evaluated against (a) no memory, (b) naive union, (c) retrieval-only, at equal compute. The gate is a held-out gain that survives a fresh family and a poison injection. Until then the honest status is **PARTIAL**.
