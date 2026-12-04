# E312 — Final report: the corruption budget of certificate verification

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: CORRUPTION_BUDGET_SUPPORTED.** E306 proved a minimal certificate sound under a
truthful audit; E310 showed a captured auditor forges it; E311 measured the risk as overlap
grows. E312 prices the attack. The answer is sharp and small:

> **Forging a certificate costs about four lies. Denial costs one.**

A captured certificate claims the decoy rule, which differs from truth exactly on the
identifier's lie set D. An auditor with two lying oracles confirms it exactly when it flips
every certificate row that lies in D — that is **|X ∩ D|** rows, the certificate's
contamination, not the size of D.

## The price

| quantity (captured certificates) | value |
|---|---|
| mean contamination m = \|X ∩ D\| | **3.71 rows** |
| mean identifier lie set \|D\| | 61.12 rows |
| price ratio m / \|D\| | **6.1%** |
| strategic auditor at budget m | **24/24 forged** |
| random auditor at budget m | 0/480 forged (0.0%) |
| 2-of-3 quorum, one strategic panel at m | **0/24 forged** |
| 2-of-3 quorum, two strategic panels at m | **24/24 forged** |
| quorum total forgery budget | **7.42 rows** (12.1% of \|D\|) |
| denial with one corrupted row, captured | **24/24** |
| denial with one corrupted row, honest | **24/24** |
| model calls / API spend | 0 / $0 |

Contamination distribution across the 24 captured certificates:

| m = \|X ∩ D\| | certificates |
|---|---|
| 2 | 2 |
| 3 | 9 |
| 4 | 9 |
| 5 | 3 |
| 7 | 1 |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_strategic_price_is_contamination | **SUPPORTED** |
| H2_price_compression | **SUPPORTED** |
| H3_strategy_beats_luck | **SUPPORTED** |
| H4_quorum_doubles_the_price | **SUPPORTED** |
| H5_denial_costs_one | **SUPPORTED** |
| H6_quorum_total_budget | **DESCRIPTIVE** |
| H7_replication | **SUPPORTED** |
| H8_external_review | **BLOCKED** |

## What the run shows

1. **The price is the trust footprint.** The strategic minimum budget equals m for every
   captured certificate (24/24). It is **3.71 rows on average** against
   an identifier lie set of **61.12** — about **6.1%**.
2. **Strategy beats luck decisively.** At the same budget m a random auditor forged
   **0/480** (0.0%); the strategic auditor forged
   **24/24**.
3. **A quorum doubles the forgery price.** One captured audit panel is outvoted
   (**0/24**); two captured panels win (**24/24**), each spending m,
   for a total of **7.42 rows** — still only **12.1%** of the
   identifier's lie set.
4. **Denial is cheap.** Flipping exactly **one** certificate row denied **24/24**
   captured and **24/24** honest certificates. The attacker can always silence a
   proof for one lie; making it *lie for* him costs the contamination.
5. **Replication.** The replication salt repeats the price and the quorum boundary.

## Evidence

Signed bundle `e312-corruption-budget-2026-11-25` · standalone verifier
`verify_e312_offline.py` · tamper suite · SHA-256 claim chain over all 48 rows · OMEGA seal.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
