# E455-R Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**SEQUENTIAL_GOVERNED_RSI_SUPPORTED** — H1–H4, H5b and H6 SUPPORTED; H5 descriptive.

FIXED 0.604/0.479; RACE 0.917/0.938;
SHARED 0.917/0.854; INDEPENDENT 0.792/0.771;
UNVERIFIED 0.021/0.021; VERIFIED 0.917/0.854.
Parity replication 192 worlds: RACE 0.932, SHARED 0.948, diff +0.016.

## Hypotheses

- **H1_racing_beats_fixed**: SUPPORTED
- **H2_shared_non_inferior**: SUPPORTED
- **H3_unverified_poisoned**: SUPPORTED
- **H4_verified_resists**: SUPPORTED
- **H5_equal_budget_parity**: DESCRIPTIVE
- **H5b_parity_replication**: SUPPORTED
- **H6_governance**: SUPPORTED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e455r-stopping-rule-2026-11-28/>
- Auditor: `verify_e455r_offline.py`
- Generated: 2026-11-28T12:41:26Z

## Limits

- Constructed 256-input selection microcosm; deterministic arithmetic, not LLM agents.
- The six arms share one total experiment budget (480 experiments of 4 rows); wall-clock and money are not priced.
- The best candidate is a designed near-miss (0.9492) with a fixed gap (0.0781) to the strongest rival; this is a selection task, not rule discovery.
- The four independent racers partition the candidates and cannot compare shard-local means on a common scale; parity is the expected honest result (E425-L).
- The insider is a declared, weak adversary (one false statistic per world); not an optimal adversary.
- One host; two committed salts; 192-world parity replication; external reviewer NOT OBTAINED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
