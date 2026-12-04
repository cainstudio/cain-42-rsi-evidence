# E362-B Final Report — Batched PBFT Anchoring

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Question

Can a batch of ledger entries be covered by a single Merkle root anchored once in the live quorum,
with a per-entry inclusion proof that verifies offline against the anchored root and the receipt?

## Result

**BATCHED_ANCHOR_PROOFS.** Two live notarizations (sequences **807335**, **807343**) covered **8**
ledger entries (**4.0× fewer** anchor calls than
per-entry anchoring). All **8/8** inclusion proofs
recompute to their anchored root; both receipts verify offline; a tampered entry fails its proof; an
unreachable anchor fails closed and records nothing.

## Hypotheses

- **H1_batched_anchors** — SUPPORTED
- **H2_inclusion_proofs** — SUPPORTED
- **H3_tamper_rejected** — SUPPORTED
- **H4_anchor_down_writes_nothing** — SUPPORTED
- **H5_anchor_call_reduction** — SUPPORTED
- **H6_external_review** — BLOCKED

## Honest limits

- Live study: the QaaS cluster was reachable at run time; receipts and proofs verify offline.
- The batching coordinator is study-side; the issuer still anchors per entry when the gate is enabled.
- A batch is anchored after its entries are written; the per-entry proof makes each entry verifiable, but the synchronous accept gate of E357-A is not combined with batching here.
- The cluster is cain-mr-03, quarantined for customer anchoring; a study anchor, not a customer safety claim.
- One host; 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

## Evidence

- Bundle: <https://clawx.click/evidence/e362b-batched-anchor-2026-11-26/>
- Verifier: `verify_e362b_offline.py`
- Generated: 2026-11-26T13:46:27Z
