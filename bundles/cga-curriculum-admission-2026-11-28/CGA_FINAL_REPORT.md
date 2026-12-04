# CGA Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**NOT_SUPPORTED** (preregistered). With a 1-point admission check the colony solves
0/2 of 24 sealed tasks and admits
21/21 forged macros; with 2, 4, 8 and 10 points it solves
0/2, 0/3, 6/11, 24/18, 24/24. Only the full check admits none.

## Hypotheses

- **H1_full_verification_matches_honest**: SUPPORTED
- **H2_small_sample_admits_and_costs**: SUPPORTED
- **H3_monotone_in_sample**: SUPPORTED
- **H4_eight_is_near_full_but_not_exact**: NOT_SUPPORTED
- **H5_shared_beats_isolated**: SUPPORTED
- **H6_integrity_and_no_authority**: SUPPORTED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/cga-curriculum-admission-2026-11-28/>
- Auditor: `verify_admission_offline.py` (re-derives the whole campaign and the forgery checks from the revealed salts)
- Generated: 2026-11-28T16:28:28Z

## Limits

- Constructed permutation microcosm (S10); deterministic arithmetic, not LLM agents.
- The captured agent signs six near-miss solutions whose words agree on exactly 8 of 10 points; the near-miss and the sample are designed, not optimal.
- Verification samples N distinct inputs without replacement; other verification designs are not tested.
- Shards and the cross-shard sealed composition are designed.
- Two salts on one host; the examiner is a program, not an independent reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
