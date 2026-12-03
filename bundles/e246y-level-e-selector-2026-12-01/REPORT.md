# E246-Y — Level-E: autonomous discovery of a regime-conditioned improvement selector

**Verdict: `LEVEL_E_PARTIAL` · 3/8 hypotheses.** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

A selector maps four measurable regime features to one of twelve declared research instruments. The organism searches 96 declared one-rule candidates at a fixed budget of 96 selector-evaluations per arm and is evaluated on 48 sealed regimes per salt whose parameter values are disjoint from the 8 meta-dev regimes.

## Result

- Discovery beats the frozen baseline: **+0.228** and **+0.236** net discoveries per campaign (CONFIRMED on both salts).
- Experience-guided vs random: **INFORMATIVE_NULL** / **NEGATIVE** (mean +0.028 / -0.102).
- Recursive vs guided: **INFORMATIVE_NULL** / **CONFIRMED** — not established on both salts.
- A selector is not better than the best fixed instrument on salt 1 (-0.009); the feature-permutation audit shows the gain is closer to a better instrument than to a discovered regime map.
- Cross-lineage verified exchange solves **24/24** against random exchange 16/24 and 19/24 and isolated 0/24 on both salts.

## What this establishes

An improvement *selector* can be discovered from the organism's own outcomes and transfers to unseen regimes at an equal search budget. What is **not** established is that the discovery process improves itself: five of the six meta-hypotheses fail, and the gain survives feature permutation. The result is bounded, single-step and honest.

## Limits

- constructed sparse-discovery microcosm; not a customer workload and not an external benchmark
- the instrument set and the 96-rule selector grammar are declared by the designer; the organism discovers the MAPPING, not the grammar
- sealed regimes are a fresh parameter grid in the same generator family (near transfer, not cross-domain)
- R_B_RANDOM/C/D/E are matched at 96 selector-evaluations, but the campaign simulator table is precomputed once (common random numbers), so 'cost' is search cost, not simulation cost
- two salts, one host, no external reviewer, no independent reproduction
- A_FROZEN spends no search; its cost is the null, not a matched competitor
