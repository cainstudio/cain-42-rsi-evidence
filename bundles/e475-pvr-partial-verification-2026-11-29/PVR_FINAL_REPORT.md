# PVR Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**NOT_SUPPORTED** (preregistered). H1 (q cancels), H2 (accuracy regime), H3 (q=0.5 still beats never) and H5 (integrity) are SUPPORTED;
**H4 NOT_SUPPORTED**: at q=0.5 the q-aware threshold raises total loss (238.7 vs 227.3 and
225.3 vs 224.3) because the budget is not binding.

## Hypotheses

- **H1_q_cancels_in_the_ranking**: SUPPORTED
- **H2_ranking_wins_when_the_verifier_is_accurate**: SUPPORTED
- **H3_ranking_still_wins_at_q_0_5**: SUPPORTED
- **H4_q_aware_threshold_helps_at_low_q**: NOT_SUPPORTED
- **H5_integrity_and_q_record**: SUPPORTED
- **H6_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e475-pvr-partial-verification-2026-11-29/>
- Auditor: `verify_pvr_offline.py` (re-derives all nine worlds × seven arms from the salts, every q group mean and hypothesis)
- Generated: 2026-11-28T22:30:09Z

## Limits

- Constructed microcosm; the verifier finds a defective claim with probability q and otherwise passes it.
- Total = surviving loss + verification spend; a missed defect costs its severity.
- q is constant per world and known to the STOP_Q arm; an unknown or claim-specific q is not tested.
- Three q values; an adversarial q is not modelled.
- Nine worlds per salt on one host; the auditor re-derives every world, budget and policy.
- External reviewer NOT OBTAINED; not general RSI, not AGI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
