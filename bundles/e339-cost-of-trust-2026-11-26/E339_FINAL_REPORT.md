# E339 — Final report: Verify Cheaply or Re-identify Expensively

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: CHEAP_VERIFICATION_DOMINATES.** E335 checks an anchor's certificate before the labels are
spent. The obvious alternative is to re-identify the rule through an independent panel and buy only
if the two identifications agree. Both are exact against a single outvoted liar. E339 prices them.

| quantity | result |
|---|---|
| cells (2 salts x 2 grammars x 6 worlds x 3 panels) | **72** |
| wrong anchors / correct anchors | **24** / **48** |
| unverified purchase: wrong families under two_decoy3 | **100.0%** of 24 |
| certificate check (CERT_P2): wrong accepted | **0** |
| second identification (REID_ONE): wrong accepted | **0** |
| false refusals: certificate check / re-identification | **0.0%** / **0.0%** |
| mean checking cost: certificate rows / re-identification labels | **16.61** / **35.50** (**46.8%**) |
| net label saving: certificate check / re-identification | **+429** / **-931** |
| shared-lie re-identification: wrong accepted | **100.0%** |
| model calls / API spend | **0 / $0.00** |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_both_exact | **SUPPORTED** |
| H2_no_false_refusals | **SUPPORTED** |
| H3_check_is_cheaper | **SUPPORTED** |
| H4_only_check_is_self_funding | **SUPPORTED** |
| H5_shared_reid_fails | **SUPPORTED** |
| H6_replication | **SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What the run shows

1. **Both checks are exact.** The certificate check and the second independent identification each
   accepted **0** wrong anchors and refused
   **24/24**, with
   **0.0%** false refusals of 48 correct
   anchors.
2. **The certificate is about half the price.** A check costs **16.61** rows on
   average; a second identification costs **35.50** labels — a ratio of
   **46.8%**.
3. **Only the cheap check pays for itself.** The certificate check saved **429**
   net labels across the run; the second identification lost **931**, because
   it costs more labels than the purchase it is trying to protect.
4. **Re-identification must be independent.** A second identification through a panel that repeats
   the identifier's lie set accepted **100%** of wrong anchors.
5. **Replication** repeats both exactness, the zero false refusals and the sign of the economics on
   the second committed salt (certificate net **+201**,
   re-identification net **-469**).

## The practical rule

You do not need a second identification to check a claim. Verify the claim's **certificate** through
an independent panel: it is exact against an outvoted liar, costs about half as much, and is the only
option that pays for the labels it saves. If you do re-identify, the second panel must be independent
of the first.

## What this does not show

The worlds are constructed exact-length DNF instances; the learner, certificate and purchase engines
are the published E306/E334/E335 engines, pinned by SHA-256. The verifier oracles are modelled by flip
masks, not deployed. The purchase is computed once per cell and discarded on refusal. Label counts are
a design cost, not money or latency; a second identification is one panel, not a three-way consensus.
One host, 0 model calls, external reviewer NOT OBTAINED, engine source withheld; the verifier
recomputes every hypothesis from the raw cells.

## Evidence

The bundle carries the preregistration and freeze, both revealed salts, all 72 cells, the
row chain, the manifest and the standalone verifier. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
