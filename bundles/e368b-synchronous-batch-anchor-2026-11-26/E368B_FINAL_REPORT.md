# E368-B Final Report — Synchronous Batch Anchoring

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Question

Can the issuer itself batch: a lift joins a batch, blocks until the batch's Merkle root is notarized
in the live quorum, and is committed only then — with an inclusion proof — while an unreachable
anchor writes nothing?

## Result

**SYNCHRONOUS_BATCH_ANCHOR_SUPPORTED.** Eight lifts with batch size 4 were accepted under **two** live notarizations
(4× fewer anchors), and every row carries an inclusion proof. All **11** batch proofs recompute and
all **13** carried receipts verify offline over **5** distinct commitments. Every accepted lift's
anchor finished before the lift was accepted. A partial batch flushed on timeout with one anchor.
An unreachable anchor refused **4/4** lifts with `ANCHOR_FAILED` and wrote **0** rows. The opt-out
control still uses one anchor per lift.

## Arms

| arm | lifts | batch | accepted | anchors | rows | proofs |
|---|---|---|---|---|---|---|
| batch4 | 8 | 4 | 8 | 2 | 8 | 8 |
| early | 3 | 8 (0.8 s) | 3 | 1 | 3 | 3 |
| down | 4 | 4 | 0 | 0 | 0 | 0 |
| optout | 2 | off | 2 | 2 | 2 | 0 |

## Hypotheses

- **H1_batch_coverage** — SUPPORTED
- **H2_proofs_and_receipts** — SUPPORTED
- **H3_synchronous_order** — SUPPORTED
- **H4_anchor_down_fails_closed** — SUPPORTED
- **H5_early_flush** — SUPPORTED
- **H6_optout_per_entry** — SUPPORTED
- **H7_external_review** — BLOCKED

## Deviations (all disclosed, all pre-result except D3)

- **D1** — the first launch hit transient HTTP errors on the anchor (only one of two batches
  anchored). A bounded retry (3 attempts, 1.5 s linear backoff, only 429/5xx and timeouts) plus 4 s
  inter-arm spacing was added before any successful run; the failed report is preserved as v1.
- **D2** — the second launch accepted the batch arm but the opt-out control's two concurrent
  non-batch lifts forked the chain. The read-prev/insert phase is now serialized by a process lock
  in every mode (the batch anchor still happens before the lock); H2 accounting was corrected to
  check all carried receipts plus 5 distinct digests. The second report is preserved as v2.
- **D3** — reporting only: `live_notarizations` now counts the two per-entry opt-out anchors (5,
  recomputed from the raw arms). No row, proof, receipt, arm or hypothesis changed.

## Honest limits

- Live study: the QaaS cluster was reachable at run time; receipts and proofs verify offline.
- Single process, one host: the ledger commit lock and the batch barrier are in-process; a multi-process deployment needs a shared queue and a distributed commit lock.
- The anchor is a study anchor on cain-mr-03, quarantined for customer anchoring; not a customer safety claim.
- Each lift's commitment is a statement commitment computed before the chain insert; the chain and the proof are checked separately.
- The batch waits for a full batch or a flush timeout; a timeout flushes a partial batch (measured separately).
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

## Evidence

- Bundle: <https://clawx.click/evidence/e368b-synchronous-batch-anchor-2026-11-26/>
- Verifier: `verify_e368b_offline.py`
- Generated: 2026-11-26T15:19:53Z
