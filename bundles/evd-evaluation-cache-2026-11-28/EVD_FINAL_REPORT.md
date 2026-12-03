# EVD Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**CACHE_NOT_A_WITNESS_SUPPORTED** (preregistered). With a 128-label budget, the cache observes
**128.0 / 128.0** distinct rows against
**95.0 / 96.5** without it, and converts that into
**46.5% / 47.5%** power against
**32.5% / 29.5%**.
Counting repeated reports as independent inflates the null false-promotion rate to
**7.0% / 13.0%**;
counting distinct rows holds it at **0.0% / 0.0%**.

## Hypotheses

- **H1_cache_buys_distinct_experiments**: SUPPORTED
- **H2_naive_cache_inflates**: SUPPORTED
- **H3_ess_holds_alpha**: SUPPORTED
- **H4_cache_buys_power**: SUPPORTED
- **H5_integrity_and_no_authority**: SUPPORTED
- **H6_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/evd-evaluation-cache-2026-11-28/>
- Auditor: `verify_evd_offline.py` (rebuilds the worlds, designs, requests, all five arms, every promotion, every
  aggregate and every hypothesis from the salts; verifies the manifest, hashes, Merkle root and every
  governed-memory signature)
- Generated: 2026-11-28T19:48:17Z

## Limits

- Constructed microcosm: 256 Bernoulli rows in 16 disjoint designs; a campaign is 96 design requests under a 128-label budget.
- The eight agents draw designs from the committed salt, not from a learned policy; the study measures evidence accounting, not agent intelligence.
- Only row-level caching within a campaign is tested; cross-campaign caches, design-level caches and partial-credit reuse are not.
- The promotion rule is a one-sided 99% Wilson bound; other boundaries, alpha levels and sequential designs are not tested.
- The duplication is designed by a shared 16-design pool; an adversary that targets the most favourable designs is not modelled.
- Two salts on one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
