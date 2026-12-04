# E374-L Final Report — Leased Queue with Crash Recovery

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Question

Can a lease let a surviving process reclaim a dead leader's batch with the same batch_id and the same
commitments, so the Merkle root is identical — recovering a crash after the claim and a crash after
the anchor without a second commitment?

## Result

**LEASED_QUEUE_CRASH_RECOVERY_SUPPORTED.** In the claim-crash arm the leader was killed after claiming batch 1; a second
leader reclaimed it after the lease and anchored both batches. In the anchor-crash arm the leader
anchored batch 1 and was killed before writing results; the second leader reclaimed and **re-anchored
the same root**. A healthy leader reclaimed nothing. Every arm accepted **8** lifts under **2**
batches with **8/8** proofs and receipts over **2** roots; a reclaim raised exactly the four rows of
the dead batch to attempt 2.

## Hypotheses

- **H1_claim_reclaim** — SUPPORTED
- **H2_anchor_crash_reclaim** — SUPPORTED
- **H3_lease_hold** — SUPPORTED
- **H4_no_second_commitment** — SUPPORTED
- **H5_attempts_bounded** — SUPPORTED
- **H6_receipts_offline** — SUPPORTED
- **H7_external_review** — BLOCKED

## Deviation D1 (disclosed, pre-result)

The first live run anchored all eight lifts and wrote both batches to the queue (two sequences, eight
done rows) and the lease/reclaim path worked (four rows at attempt 2 in both crash arms). But four
submitters in each crash arm reached their **client-side** 40 s deadline while the live quorum was
slow, so they recorded `ANCHOR_FAILED TIMEOUT` and wrote no ledger row. The waiter bound is now 180 s
(anchor timeout 30 s, 3 retries), so a slow quorum delays a waiter instead of failing it. The failed
report is preserved as `E374L_RUN_REPORT.v1.json`.

## Honest limits

- Live study: the QaaS cluster was reachable at run time; receipts and proofs verify offline.
- Two OS processes (plus a leader harness) on one host share one SQLite file (WAL); not a multi-host or network boundary.
- Reclaim is bounded by CAIN_JIT_BATCH_MAX_ATTEMPTS; an expired lease is reclaimed with the same batch_id and commitments, so the root is identical. A re-anchor of the same digest may still reach the quorum twice; no second commitment is created.
- Study-only fault injection (CAIN_JIT_BATCH_FAULT) kills the leader after the claim or after the anchor; it is off by default.
- The anchor is a study anchor on cain-mr-03 (quarantined for customer anchoring), not a customer safety claim.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

## Evidence

- Bundle: <https://clawx.click/evidence/e374l-leased-queue-2026-11-26/>
- Verifier: `verify_e374l_offline.py`
- Generated: 2026-11-26T16:49:02Z
