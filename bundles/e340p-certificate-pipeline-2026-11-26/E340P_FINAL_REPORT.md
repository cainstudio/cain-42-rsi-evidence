# E340-P — Final report: The Certificate Pipeline, End to End

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: END_TO_END_PIPELINE_EXACT.** E334 buys disjoint certificates, E335 checks the anchor
before the labels are spent, and E339 prices the check. E340-P runs the whole pipeline and ablates
the order.

| quantity | result |
|---|---|
| cells (2 salts x 2 grammars x 8 worlds x 3 panels) | **96** |
| wrong anchors / correct anchors | **32** / **64** |
| NAIVE: wrong families retained | **32** (100% of captured) |
| VERIFY: wrong families retained | **0** |
| VERIFY: false refusals / families for true rules | **0%** / **64/64** |
| BUY_THEN_AUDIT: wrong families retained | **0** |
| price of buying before checking | **+2189 labels** |
| VERIFY net label saving vs NAIVE | **+491** |
| five-row check / half check: wrong families retained | **8** / **2** |
| retained-family one-lie denial | **25.0%** |
| model calls / API spend | **0 / $0.00** |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_hazard | **SUPPORTED** |
| H2_pipeline_exact | **SUPPORTED** |
| H3_order_matters | **SUPPORTED** |
| H4_partial_unsound | **SUPPORTED** |
| H5_self_funding | **SUPPORTED** |
| H6_replication | **SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What the run shows

1. **The unverified pipeline buys the decoy every time.** NAIVE retained **32**
   wrong families, **100%** of the 32 captured cells.
2. **Verify-then-buy is exact end to end.** It retained **0** wrong
   families, refused **0%** of 64 correct
   anchors, and retained a family for **64/64** true
   rules, each at the E334 one-lie denial of **25.0%**.
3. **The order is the contribution.** Buy-then-audit also ends with **0**
   wrong families, but it spends **2189** more labels getting there: the purchase is
   already paid for when the audit runs. A check after the fact cannot un-spend the labels.
4. **Partial checks are not a pipeline.** The five-row check retained **8**
   wrong families and the half check **2**; sampling is a bet, not a proof.
5. **The pipeline pays for itself.** VERIFY used **491** fewer labels than NAIVE,
   because it does not buy families for claims it rejects.
6. **Defence in depth is redundant here.** Auditing the first purchased certificate after a full pass
   adds **1140** labels and detects nothing new: once verification is exact, a
   later audit of the same claim cannot find a wrong family.
7. **Replication** repeats the hazard, exactness, ordering price and self-funding on the second salt
   (ordering price **+1104**, net saving **+237**).

## The practical contract

```
IDENTIFY -> VERIFY (independent, whole certificate) -> BUY (only on pass)
```

A wrong claim never reaches a retained family; correct claims are never refused; and the pipeline
costs fewer labels than buying unverified. Buy-then-audit is the same guarantee at a higher price;
partial checks and shared verifiers do not give the guarantee at all.

## What this does not show

The worlds are constructed exact-length DNF instances; the learner, certificate, purchase and
verifier engines are the published E306/E334/E335/E317 engines, pinned by SHA-256. The verifier
oracles are modelled by flip masks, not deployed. The purchase is computed once per cell; a refusal
in the VERIFY arm spends none of its labels. Label counts are a design cost, not money or latency.
One host, 0 model calls, external reviewer NOT OBTAINED, engine source withheld; the verifier
recomputes every hypothesis from the raw cells.

## Evidence

The bundle carries the preregistration and freeze, both revealed salts, all 96 cells, the
row chain, the manifest and the standalone verifier. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
