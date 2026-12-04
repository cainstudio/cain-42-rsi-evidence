# RHV Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**REVIEW_VALUE_SUPPORTED**. True/null (s1/s2): THEATRE 240/240 · 240/240; TYPICAL 230/77 · 231/65; STRONG 230/13 · 231/9; SAFE_ONLY 171/0 · 179/0; WEAK 238/194 · 239/186; FRESH 199/20 · 212/17. Crossing: 0.93 / 0.91.

## Hypotheses

- **H1_a_typical_reviewer_is_weak**: SUPPORTED
- **H2_approving_everything_is_theatre**: SUPPORTED
- **H3_the_crossing_is_about_90_percent**: SUPPORTED
- **H4_the_break_even_is_specificity**: SUPPORTED
- **H5_one_axis_is_not_enough**: SUPPORTED
- **H6_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/rhv-review-value-2026-11-29/>
- Auditor: `verify_rhv_offline.py` (rebuilds the candidates, both trial sets, the human classifier, all eight regimes and the full accuracy sweep over 2 salts × 12 worlds; verifies the manifest, file hashes/Merkle, salt commitments, every memory chain/signature and every policy/review/promotion/sweep record)
- Generated: 2026-11-28T22:51:03Z

## Limits

- Constructed 40-candidate microcosm; 20 genuine improvements and 20 nulls; a review decision is a single Bernoulli with declared sensitivity and specificity.
- The reviewer is memoryless and independent across candidates; correlated human error, fatigue, anchoring and presentation attacks are not modelled.
- The sweep assumes symmetric accuracy (sensitivity = specificity); the asymmetric arms show why both axes matter.
- The fresh gate is SAP's fixed 24-trial rule; a sequential or larger confirmation would move the crossing.
- Two salts x 12 worlds on one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
