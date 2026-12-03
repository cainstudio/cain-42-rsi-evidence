# PRC Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**EXPERIMENT_CONTRACT_SUPPORTED** (preregistered). Across 40 campaigns per salt (20 nulls, 20 real improvements),
false promotions were **0.0 / 0.0** for the signed contract, against
**0.15 / 0.2** for a naive bar, **0.5 / 0.6** for subset
fishing and **0.55 / 0.5** for peeking. True retention was
**0.75 / 0.75**. The compliance detector flagged every
non-compliant promotion and no compliant one.

## Hypotheses

- **H1_contract_controls_false_promotions**: SUPPORTED
- **H2_post_hoc_liberty_inflates_errors**: SUPPORTED
- **H3_contract_keeps_real_improvements**: SUPPORTED
- **H4_compliance_detector_is_exact**: SUPPORTED
- **H5_integrity_and_contract_ordering**: SUPPORTED
- **H6_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e466-prc-experiment-contract-2026-11-28/>
- Auditor: `verify_prc_offline.py` (re-derives the truth, every draw, all five analyses, the compliance verdict, every
  aggregate, hypothesis and the verdict from the revealed salts, and verifies the contract-before-result
  ordering plus every signed memory entry)
- Generated: 2026-11-28T19:47:46Z

## Limits

- Constructed 40-campaign Bernoulli microcosm; outcomes are deterministic draws from the committed salt, not a field study.
- The five advertised analyses (overall, first 30, last 30, odd, even) are a designed set; other post-hoc liberties are not tested.
- The contract uses a one-sided 5% normal bound on p=0.5; it controls the null error rate, and its power cost is reported.
- Compliance is a syntactic property of the signed analysis (n, statistic, threshold), not a judgment that the result is true.
- Two salts on one host; the auditor re-derives every campaign from the revealed salt.
- External reviewer NOT OBTAINED; not general RSI, not AGI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
