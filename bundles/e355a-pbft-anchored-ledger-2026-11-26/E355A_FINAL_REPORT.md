# E355-A — Final report: Live PBFT Anchoring of the Recovery Ledger Heads

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: LIVE_LEDGER_ANCHORED.** The recovery ledger is a local SQLite hash chain; E355-A anchors its head in the **live 4-replica PBFT Quorum-QaaS** and verifies the quorum receipt **offline** with the published standalone verifier. Two sealed ledger heads (E354-P and E352-Q) were notarized; a tampered head and a replay were tested.

| quantity | result |
|---|---|
| cluster / quorum | **cain-mr-03 · 3 of 4** |
| ledger head A (E354-P) | `82fa2192d22765e2a6a600770536d4c28cbc2085a8f7ca9857f004f2a4de2d71` |
| ledger head B (E352-Q) | `f2a35593a74b5baf12f2877aabb62fc9505ef0ddb0e4d6d2bd0893b57906fa76` |
| A: live notarization / sequence | **NOTARIZED · 803646** |
| B: live notarization / sequence | **NOTARIZED · 803652** |
| offline verification A / B | **NOTARIZED · NOTARIZED** |
| COMMIT_QC quorum checks | **pass** (3 distinct member signatures, verified offline) |
| tampered head | **NOT_VERIFIED** (receipt A rejects it) |
| replay | **NOTARIZED** for A; tampered **NOT_VERIFIED**; idempotent **True** |
| model calls / API spend | **0 / $0.00** |

## Hypotheses

| hypothesis | verdict |
|---|---|
| H1_live_anchor_accepted | **SUPPORTED** |
| H2_quorum_receipt | **SUPPORTED** |
| H3_offline_verification | **SUPPORTED** |
| H4_tampered_head_rejected | **SUPPORTED** |
| H5_distinct_heads | **SUPPORTED** |
| H6_replay_binds_a | **SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What the run shows

1. **The live fabric anchored the ledger.** Head A was **NOTARIZED** at sequence **803646**; head B was **NOTARIZED** at sequence **803652**.
2. **The receipt verifies offline.** Both receipts returned **NOTARIZED** / **NOTARIZED** from the published verifier with the pinned membership; the COMMIT_QC carries at least three distinct member signatures.
3. **A tampered head is rejected.** Flipping one hex character of head A made receipt A verify **NOT_VERIFIED** against the tampered digest.
4. **A replay binds the same head.** Re-notarizing head A returned a receipt that verifies **NOTARIZED** for A and **NOT_VERIFIED** for the tampered digest.

## What the receipt proves

A receipt proves that a 4-replica Byzantine-fault-tolerant cluster (f=1, quorum 3) **ordered and committed** the SHA-256 digest at that sequence. It does not prove what the digest is a hash of, who submitted it beyond the pseudonymous client id, or the wall-clock time (issued_at is the gateway's statement). It is not a safety proof of every past sequence.

## What this does not show

- Live operational anchor: the cluster was reachable at run time; the study is not reproducible offline (the receipts are).
- The cluster is cain-mr-03, operational but quarantined for customer anchoring; this is a study anchor, not a safety claim or a customer anchor.
- The receipts prove a 4-replica quorum ordered and committed the digest; they do not prove what the digest is a hash of, nor the wall-clock time.
- The API key is read from .env and never written to the report or bundle; request ids are random.
- One host for the ledger; the cluster is vendor-operated in one administrative domain.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

## Evidence

The bundle carries the preregistration and freeze, the two sealed ledger heads, the live responses and receipts, the pin, the OFFLINE verification results, the published QaaS and PBFT certificate verifiers, the manifest and the standalone E355-A verifier. The verifier re-verifies the receipts from the bundle bytes; it imports no CAIN engine code.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
