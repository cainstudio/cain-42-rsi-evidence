# E383-M — Final report: Durable, Restart-Safe, Replay-Proof Governed Shared Memory

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: DURABLE_GOVERNED_MEMORY_VERIFIED.** E380-M built the shared memory and named four unhardened limits:
process restart, replay, crash atomicity and adversarial tenant probes. E383-M closes them, keeps revocation
across restarts, and makes conflicting claims fully visible without ever letting memory grant authority.

## Measured

| property | measured |
|---|---|
| signed records written | **120** (6 agents x 20) |
| restarts | **3**, counts **[120, 120, 120]**, chain valid **True** |
| replayed nonces refused | **120/120** |
| writes by a revoked agent after restart | **20/20 refused** |
| kill before commit / after commit | **+0** / **+1** rows (no partial row; one complete row) |
| adversarial tenant probes | **0** leaks over **1000** probes |
| conflicting claims | **60** visible; **20/20** keys show all 3 values; **0** silent overwrites |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_durability | **SUPPORTED** | records, chain and contiguous sequence survive 3 process restarts |
| H2_replay | **SUPPORTED** | every replayed nonce is refused, including across a restart |
| H3_crash_atomicity | **SUPPORTED** | a kill before commit leaves no partial row; a kill after commit leaves one complete row and a valid chain |
| H4_adversarial_isolation | **SUPPORTED** | injection-shaped, wildcard, case, homoglyph and traversal tenant probes return no record |
| H5_revocation_persists | **SUPPORTED** | a revoked agent stays revoked after a restart |
| H6_conflict_visibility | **SUPPORTED** | every conflicting claim is visible and grouped; no silent overwrite; memory grants no authority |
| H7_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **Durability is real at this scope.** Three full process restarts leave the record count, the
   per-tenant hash chain and a contiguous sequence intact.
2. **Replay is closed.** 120 replayed nonces were refused after a restart — the nonce ledger is
   durable, not in-memory.
3. **Crash atomicity holds.** A child killed with an open transaction added no partial row; a child
   killed after commit left one complete record and a valid chain.
4. **Isolation survives adversarial tenant strings.** 1,000 probes using injection-shaped, wildcard,
   case-changed, homoglyph and traversal tenant names returned **0** records.
5. **Revocation is durable.** A revoked agent's writes were refused 20/20 after a restart.
6. **Conflicts are visible, not resolved by authority.** 60 claims over 20 keys were all kept and
   grouped; nothing was silently overwritten, and no claim grants authority.

## What this is not

Single host, SQLite WAL with `synchronous=FULL`, **not deployed** and not a distributed service. Tenant
isolation is a store boundary on one database, not a separate deployment or enclave. Agent keys are
derived from a study seed; real identity/KMS is not solved. Conflict resolution is **visibility only** —
the store never chooses a winner. Uncertainty is writer-declared. One host, 0 model calls, $0 API;
engine source withheld; external reviewer **NOT OBTAINED**; no third-party audit; not general intelligence. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
