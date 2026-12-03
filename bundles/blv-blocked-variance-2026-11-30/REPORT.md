# BLV-1 - which blocked variance is valid, and what survives in the RSD docket

Verdict: `BLOCKED_VARIANCE_CORRECTED` (9/9)

## Correction of BLC-1

BLC-1 re-decided the docket with a pooled within-block (fixed-effects) variance and reported 19 of 50 decidable contrasts and 9 verdict changes. BLV-1 shows that variance under-covers when the block is a sample: in a simulated clustered world it covers 0.717 and rejects 0.283 under the null. The docket's claims are about the research programme, so the block is a sample. With the cluster-robust variance (t with J-1 df; coverage 0.953, null rejection 0.047) the count is **10 -> 11 of 50** and only **1** verdict changes, not 9. BLC-1's point estimates and its 'no new positives' safety property stand; its decidability count does not. BLC-1 is preserved and annotated as superseded in interpretation.

## The three variances

plain (iid) covers 0.827 and rejects 0.173 under the null: it ignores clustering. The fixed-block variance is worse. The cluster-robust variance is the only calibrated arm and the only one that is not anti-conservative. With 12 blocks it is also underpowered for an 8-point effect (alternative rejection 0.139); that is the honest price of a super-population claim.

## The surviving docket

- META-1/G4_vs_G1_cumulative/pooled: UNDERPOWERED -> NEGATIVE

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
