# BLC-1 - blocked re-decision of the RSD-1 docket

Verdict: `BLOCKED_REDECISION_SUPPORTED` (6/6)

RSD-1 pooled every paired observation and used a plain SD/sqrt(n) standard error. The source studies paired within blocks (salt, lineage, task family) already encoded in the pair id. Blocking changes the variance estimator, never the point estimate.

Decidable contrasts (MDE <= 0.05): **10 -> 19 of 50**. **9 verdicts change**: 6 to NEGATIVE, 3 to INFORMATIVE_NULL, **0 to CONFIRMED**. By source: CMP-1 0->0 of 12, META-1 6->15 of 16, PRS-1 4->4 of 10, XGR-1 0->0 of 12.

Blocking reduces the SE where the source has a repeated-task block (median ratio ~0.33 in META-1); a random re-blocking of the same sizes does not. The correction does not rescue any claim: it makes the published meta-move failure decisive.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
