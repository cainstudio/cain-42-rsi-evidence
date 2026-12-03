# PRSI Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**NOT_SUPPORTED.** Salt 1: TOP1 **0.7500**, TOP3_ANY **0.7500**,
false accepts **0.000** / **0.042**, oracle **0.7500**.
Salt 2: TOP1 **0.6667**, TOP3_ANY **0.7500**,
oracle **0.7083**, portfolio regret **-0.0417**.

## Hypotheses
- H1_portfolio_primary: **NOT_SUPPORTED**
- H2_replication: **SUPPORTED**
- H3_no_extra_false_accepts: **NOT_SUPPORTED**
- H4_gap_guard: **SUPPORTED**
- H5_oracle_bound: **SUPPORTED**
- H6_governance: **SUPPORTED**
- H7_external_review: **BLOCKED**

## Evidence
- Bundle: <https://clawx.click/evidence/prsi-portfolio-2026-11-27/>
- Auditor: `verify_prsi_offline.py`
- Generated: 2026-11-27T15:50:00Z

## Limits
- Constructed exact-cover DNF substrate; deterministic agents, not LLM agents; 0 model calls.
- Portfolio aggregation is a vote over the top-k procedures' accepted claims; it raises recall by construction, so the false-accept test is the guard.
- Two salts on one host; one SQLite memory; tenant isolation is a query boundary.
- The 12 procedures are the pinned E423-R set; the top-k is chosen only on the selection pool.
- External reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
