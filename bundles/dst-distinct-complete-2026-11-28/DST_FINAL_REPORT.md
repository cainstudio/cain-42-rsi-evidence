# DST Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**DISTINCT_COMPLETE_SUPPORTED** (preregistered). At a per-root cap of 384, one lucky run as 384 declared ids
captures **100% / 100%** for **1 run**; under one run id it captures
**0% / 0%**. Selective reporting with distinct runs captures
**95% / 88%** at **19615** runs (**490×** the honest 40);
publishing every run captures **0% / 0%**. At cap 4 every regime captures 0%.

## Hypotheses

- **H1_duplication_needs_distinctness**: SUPPORTED
- **H2_selection_survives_a_receipt_at_a_price**: SUPPORTED
- **H3_either_property_alone_leaves_an_attack**: SUPPORTED
- **H4_honest_control**: SUPPORTED
- **H5_integrity_and_no_authority**: SUPPORTED
- **H6_limit_a_small_cap_is_the_cheapest_defence**: LIMIT_CONFIRMED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/dst-distinct-complete-2026-11-28/>
- Auditor: `verify_dst_offline.py` (re-derives every vote, run count, cost ratio, selection and the verdict from the salts)
- Generated: 2026-11-28T21:39:55Z

## Limits

- Constructed selection microcosm: a run is a 40-trial Bernoulli sample, not a model call; the study measures the price of a vote, not the research procedures.
- Every honest draw and the unselected attacker run come from the committed salt; the selected distinct run is modelled at the exact conditional mean E[X | X >= bar], so DISTINCT is an analytic price, not a fresh Monte Carlo of the tail.
- The bar is 25 of 40 (the declared truth 0.62 rounded up); other bars change the price and are not swept.
- Duplicate ids are modelled by one run id under COMPLETE and by distinct declared ids under OPEN; a real system must bind the id to an execution receipt and store the full run log.
- Roots and run ids are declared and pinned out of band; an adversary that can forge a receipt defeats the rule.
- Forty worlds per salt, two salts, one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
