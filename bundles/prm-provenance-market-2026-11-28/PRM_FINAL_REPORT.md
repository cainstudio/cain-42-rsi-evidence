# PRM Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**PROVENANCE_MARKET_SUPPORTED** (preregistered). Ten honest roots with K distinct verified experiments. Bought roots
needed to capture (median, salt 1 / salt 2): one vote per root **24 / 26** at every K; verified work
**24 / 26** at K=1, **50 / 51** at K=2, **100 / 100** at K=4; unverified work
**6 / 7**, **12 / 13**, **26 / 25**. Bond per root for a 1,000-trial capture under verified work:
**7.08 → 3.40 → 1.70** (salt 1), **6.54 → 3.33 → 1.70** (salt 2).

## Hypotheses

- **H1_verified_work_buys_voice**: SUPPORTED
- **H2_unverified_work_collapses**: SUPPORTED
- **H3_bond_price_halves**: SUPPORTED
- **H4_honest_control**: SUPPORTED
- **H5_integrity_and_no_authority**: SUPPORTED
- **H6_limit_work_is_the_only_lever**: LIMIT_CONFIRMED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/prm-provenance-market-2026-11-28/>
- Auditor: `verify_prm_offline.py` (re-derives every sample, threshold, bond price and selection from the salts)
- Generated: 2026-11-28T21:03:52Z

## Limits

- Constructed selection microcosm: a task outcome is a declared success rate, not a model call; the study measures promotion policy and price, not the research procedures.
- Every draw is deterministic from the committed salt, so the auditor re-derives every sample, every threshold and every bond price.
- A bought root's run is genuine but selectively reported (the best of 2,048 runs); its four reports share one experiment id, so verified work counts it once and unverified work counts it four times.
- Provenance roots and experiment ids are declared and pinned out of band; an adversary that can forge a root or an execution receipt defeats the rule, which is identity/attestation and outside this study.
- Forty worlds per salt, two salts, one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
