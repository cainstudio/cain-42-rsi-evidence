# E373-D Final Report — Cross-Process Batch Anchor

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Question

Can two OS processes submit to one shared batch queue, with exactly one process claiming and anchoring
each batch under SQLite's write lock, and one ledger chain ordered across processes — while an
unreachable anchor writes nothing?

## Result

**CROSS_PROCESS_BATCH_ANCHOR_SUPPORTED.** Two processes accepted **8** lifts under **2** notarizations (sequences
812033 / 812036), with **two different batch leaders**. All **8** inclusion proofs recompute and
**8/8** receipts verify offline over **2** roots. The cross-process chain is valid and every lift was
accepted after its batch anchor returned. An unreachable anchor wrote **0** rows and left **4** queue
errors; the opt-out control anchored every lift individually.

## Arms

| arm | processes | lifts | batches | accepted | anchors | rows |
|---|---|---|---|---|---|---|
| cross4 | 2 | 8 | 2 | 8 | 2 | 8 |
| down | 1 | 4 | 0 | 0 | 0 | 0 |
| optout | 1 | 2 | 0 | 2 | 2 | 2 |

## Hypotheses

- **H1_cross_process_batches** — SUPPORTED
- **H2_proofs_and_receipts** — SUPPORTED
- **H3_cross_process_chain_and_order** — SUPPORTED
- **H4_anchor_down_fails_closed** — SUPPORTED
- **H5_optout_per_entry** — SUPPORTED
- **H6_no_duplicate_commitment** — SUPPORTED
- **H7_external_review** — BLOCKED

## Deviation D1 (disclosed, pre-result)

The first live run completed the cross-process arm (8 lifts, 2 batches, 2 anchors, 8/8 proofs and
receipts, one chain), the down arm and every cross-process hypothesis; the opt-out control was refused
by a transient QaaS connection drop. A dropped connection (`RemoteDisconnected` / `ConnectionResetError`)
is now retried with the same bounded budget as a timeout (an `ECONNREFUSED` still fails immediately) and
a 6 s pause precedes the control arm. The failed report is preserved as `E373D_RUN_REPORT.v1.json`; no
world, arm, hypothesis or threshold changed.

## Honest limits

- Live study: the QaaS cluster was reachable at run time; receipts and proofs verify offline.
- Two OS processes on one host share one SQLite file (WAL); this is not a multi-host or network boundary.
- A claimed batch whose leader dies is never accepted: submitters fail closed at the hard deadline; crash recovery of a claimed batch is not implemented.
- The commitment is computed before the chain insert; the chain (BEGIN IMMEDIATE across processes) and the proof are checked separately.
- The anchor is a study anchor on cain-mr-03 (quarantined for customer anchoring), not a customer safety claim.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

## Evidence

- Bundle: <https://clawx.click/evidence/e373d-cross-process-batch-2026-11-26/>
- Verifier: `verify_e373d_offline.py`
- Generated: 2026-11-26T16:09:23Z
