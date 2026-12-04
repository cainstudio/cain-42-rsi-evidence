# E341-M — Final report: Mid-Pipeline Capture

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: MIDPIPELINE_CAPTURE_FAILS_CLOSED.** E340-P established `IDENTIFY → VERIFY → BUY` with one
label source throughout. E341-M changes the source **after** the anchor was verified: the identifier
was honest, the certificate check passed, and then the purchase panel was captured.

| quantity | result |
|---|---|
| cells (2 salts x 2 grammars x 6 worlds) | **24** |
| honest anchors / certificates verified | **24** / **24** |
| one outvoted liar at purchase: four certificates | **100%**, denial 25% |
| two captured oracles: valid family | **0%** |
| far captured oracles: valid family | **4.2%** (1/24, a true-rule family the far decoy did not touch) |
| wrong families retained under any capture | **0 / 0** |
| labels spent on a captured attempt / an honest one | **15.4** / **65.5** (24%) |
| retry from an honest source: valid family | **100%** |
| retry extra labels over an honest purchase | **+15.4** |
| model calls / API spend | **0 / $0.00** |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_one_liar_harmless | **SUPPORTED** |
| H2_capture_fails_closed | **SUPPORTED** |
| H3_typed_refusal_no_wrong_family | **SUPPORTED** |
| H4_failure_stops_early | **SUPPORTED** |
| H5_retry_recovers | **SUPPORTED** |
| H6_replication | **SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What the run shows

1. **One liar at purchase is harmless.** An outvoted liar still built four valid certificates in
   **100%** of cells, at the same 25% one-lie denial.
2. **A captured purchase fails closed.** Two coherent decoy liars built a valid family in
   **0%** of cells; the near-capture never produced a wrong
   family. The one far-capture success (1/24) was a true-rule family whose rows the far decoy did not
   touch, not a decoy family.
3. **The refusal is typed, not silent.** Every captured attempt stopped with `other_rule` — the
   builder's own uniqueness check refusing to certify a rule that is not unique under the labels it
   just read. No wrong family was ever retained.
4. **Failure stops early.** A captured attempt spends **15.4** labels
   before the stop, against **65.5** for a successful purchase
   (24%). The guard is not free, but it
   is cheap relative to the family it refuses.
5. **Recovery is explicit and priced.** Re-purchasing from an honest source after the refusal reached
   a valid correct family in **100%** of cells, for **+15.4**
   extra labels over an honest purchase. The pipeline does not silently retry or silently accept.
6. **Replication** repeats the harmless liar, the captured refusal, the zero wrong families and the
   retry.

## The hardening rule

Verification is a statement about the labels that were read, not a licence for every later read. The
purchase stage must re-check its own labels — and it does: a capture after verification is a typed
refusal, never a family for the decoy. Recovery is an explicit, priced retry from an independent
source.

## What this does not show

Constructed exact-length DNF worlds; the E306 learner/certificate and E334 builder engines are pinned
by SHA-256. The purchase panels are modelled by flip masks, not deployed. The captured source is
static; an adversary that alternates honest and captured labels is not tested, and the retry is one
retry, not an escalating policy. Label counts are a design cost, not money or latency. One host,
0 model calls, external reviewer NOT OBTAINED, engine source withheld; the verifier recomputes every
hypothesis from the raw cells.

## Evidence

The bundle carries the preregistration and freeze, both revealed salts, all 24 cells, the
row chain, the manifest and the standalone verifier. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
