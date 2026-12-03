# OEC-2 — top-k proposal: the bottleneck moved

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: `NOT_SUPPORTED`** · external review NOT OBTAINED · 0 model calls

| salt | FLAT | TOP1 | TOPK | UNVERIFIED | BLOAT | ORACLE |
|---|---|---|---|---|---|---|
| f97eeced | 0.771 | 0.730 | 0.746 | 0.764 | 0.762 | 0.676 |
| f15c1264 | 0.699 | 0.706 | 0.876 | 0.861 | 0.725 | 0.800 |

Sealed depth-3 accuracy (200 fresh labels; each procedure re-fitted on 80 sealed samples).

## Hypotheses
- **H1_topk_reaches_depth**: False
- **H2_gating_was_the_bottleneck**: False
- **H3_verification_still_necessary**: False
- **H4_two_step_chain**: False
- **H5_size_is_not_mechanism**: False
- **H6_restart_reproduces**: True
- **H7_negative_transfer_refused**: True
- **H8_external_review**: BLOCKED

## What the experiment found
1. **Gating mattered on one salt only.** On salt `f15c1264` TOPK reached
   **0.876** against TOP1 **0.706** and FLAT
   **0.699** — a **+0.170** gain over the old
   trigger. On salt `f97eeced` TOPK **0.746** was *below* FLAT
   **0.771**.
2. **Library growth can hurt.** On that salt every composition arm admitted X2, yet TOPK and UNVERIFIED
   scored below the two-mechanism library. The exploratory decomposition shows the 40-sample validation
   selector choosing X2 over the incumbent; more members means more chances to pick a validation-noise
   winner. The constraint is **selection resolution**, not proposal.
3. **The verification advantage did not replicate.** TOPK and UNVERIFIED are close on both salts; OEC-1's
   H2 ("verification necessary") does not hold under the top-k rule. Reported as FAIL.
4. **The two-step chain was not reached.** X3 was never admitted, because the 2-group development
   environments reward X2 and penalise a third group. H4 FAIL, no ancestor row.
5. **Integrity held.** Restart reproduced the sealed vector exactly (H6); the refused composition was
   admitted zero times (H7).

## Where the bottleneck now sits
**Choosing among verified members, not proposing them.** The next experiment must compare selection
procedures at equal sealed budget — larger validation samples, paired comparisons, or a held-out
selection set committed before fitting — and must keep a two-mechanism library as a control so that
"more capability" cannot be confused with "more candidates".

## Verify it yourself
`python3 -I verify_oec2_offline.py .`