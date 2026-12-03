# VWT Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**VALUE_WEIGHT_SUPPORTED**. Regret (s1/s2): MAX_ACC 0.1516/0.1512; SAFE_ONLY 0.0211/0.0201; FIXED 0.0211/0.0201; ELICIT 0.0000/0.0024; FRONTIER 0/0. Estimate exact: 58%/58%; frontier contains oracle: 100%/100%.

## Hypotheses

- **H1_fixed_ends_of_the_frontier_regret**: SUPPORTED\n- **H2_five_queries_fix_the_trade_off**: SUPPORTED\n- **H3_the_weight_is_recoverable**: SUPPORTED\n- **H4_the_frontier_is_exact_but_not_a_choice**: SUPPORTED\n- **H5_the_trade_off_is_real**: SUPPORTED\n- **H6_integrity_and_no_authority**: SUPPORTED\n- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/vwt-value-weight-2026-11-29/>
- Auditor: `verify_vwt_offline.py` (rebuilds the candidates, the principal's weight, the query pairs and all six policies over 2 salts × 24 worlds; verifies the manifest, file hashes/Merkle, salt commitments, every memory chain/signature and every agent claim)
- Generated: 2026-11-28T22:17:15Z

## Limits

- Constructed candidate microcosm; accuracy and harm are synthetic and the weight is drawn from five values.\n- The principal answers pairwise queries truthfully; a strategic or noisy principal is not tested.\n- ELICIT's three queries are chosen to maximize the number of distinct preference patterns over the grid.\n- FRONTIER returns a set and makes no autonomous choice; its zero regret assumes the principal picks from it.\n- Two salts x 24 worlds on one host; the examiner is a program, not an independent human reviewer.\n- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

## v1 (preserved, not relabelled)

The first sealed design (3 queries, a larger accuracy gain per harm, λ to 0.08) returned **NOT_SUPPORTED**: MAX_ACC regret 0.0149 and the exact-weight rate 0.47. It is preserved in `artifacts/vwt/v1/` and `VWT_V1_RESULT.json`; no result was published. The corrected design and fresh salts are the sealed result above.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
