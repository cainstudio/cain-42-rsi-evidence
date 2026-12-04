# E352-Q — Final report: Lift Quotas and the Revocation-Event Ledger

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: LIFT_QUOTA_ENFORCED.** E350-G bounded one epoch. E352-Q bounds the **principal**: a lifetime lift quota, a rolling-window quota, a repeated-cycle alert, and an append-only hash-chained revocation-event ledger, so a revoke → lift loop cannot run forever.

| quantity | result |
|---|---|
| cells (2 salts x 2 grammars x 2 worlds) | **8** |
| PARITY | **8/8** |
| lifetime quota: first three / fourth | **8/8 · 8/8** refused `LIFT_QUOTA_EXHAUSTED` |
| repeated-cycle flag on the third lift | **8/8** |
| rolling window: third / after 2.2 s | **8/8** refused · **8/8** allowed |
| revocation events / chain | **64 · True** |
| lift ledger / chain | **48 · True** |
| lift signatures re-verified | **48 / 48** (standalone verifier) |
| model calls / API spend | **0 / $0.00** |

## Hypotheses

| hypothesis | verdict |
|---|---|
| H1_lifetime_quota | **SUPPORTED** |
| H2_repeated_cycle_flag | **SUPPORTED** |
| H3_rolling_window | **SUPPORTED** |
| H4_event_ledger | **SUPPORTED** |
| H5_parity | **SUPPORTED** |
| H6_external_review | **BLOCKED** |

## What the run shows

1. **A lifetime quota stops the loop.** The first three lifts across three revocation epochs were accepted; the fourth was refused `LIFT_QUOTA_EXHAUSTED` in **8/8**.
2. **The third lift is flagged.** `repeated_cycle` is true on the third lift and false on the first two in **8/8** — the alert is visible before the quota bites.
3. **A rolling window bounds bursts.** With two lifts per 2 s, the third was refused `LIFT_WINDOW_EXHAUSTED` in **8/8**; after a 2.2 s wait a lift was accepted in **8/8**.
4. **Every revocation is on an event ledger.** **64** revocation events and **48** lifts are hash-chained (event chain **True**, lift chain **True**); the standalone verifier re-verifies **48** Ed25519 signatures.

## The recovery contract

`revoke_principal` appends an event to `jit_revocation_events` (hash-chained). `lift_principal` checks, in order: the v2 reason/ticket, the epoch, one lift per epoch, the **lifetime quota** (`CAIN_JIT_LIFTS_PER_PRINCIPAL`), the **rolling window** (`CAIN_JIT_LIFTS_PER_WINDOW` per `CAIN_JIT_LIFT_WINDOW_SECONDS`), the 300 s window and the two-approver signature. A lift after two prior lifts carries `repeated_cycle: true`.

## Replication

The second salt repeats the direction: PARITY **4/4**, lifetime fourth refused **4/4**, repeated flag **4/4**, window third refused **4/4**, post-wait allowed **4/4**. Replication verdict: **NOT_SUPPORTED**.

## What this does not show

- Constructed exact-length DNF worlds; E306/E334 and the production paths are pinned by SHA-256.
- Two OS processes on one host share SQLite; not multi-host or a network boundary.
- The lifetime quota (3) and the rolling window (2 per 2 s for the test) are policy, not proofs of the right policy.
- The reason and ticket are recorded, not validated against an external ticketing system.
- The ledgers are hash-chained for detection in the verifier; SQLite itself is not tamper-proof.
- One host; 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

## Evidence

The bundle carries the preregistration and freeze, both revealed salts, the shared-key and approver commitments, all 8 cells, both ledgers, the 48 lift statements and signatures with the public keys, the chains, the manifest and the standalone verifier. The verifier recomputes the summary and verdict, rebuilds both chains and re-verifies every signature; it imports no CAIN code.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
