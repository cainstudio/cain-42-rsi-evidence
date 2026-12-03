# CDM Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**COVERAGE_DIVIDEND_SUPPORTED** (preregistered; H1–H6 SUPPORTED, H7 external review BLOCKED).

- Shared memory: **240.0 / 240.0** distinct pairs, **24.00 / 24.00** sealed solved.
- Private memories: **152.2 / 152.8** distinct pairs, **9.46 / 9.54** solved.
- Perfect static partition: **24.00 / 24.00**; shared matches it.
- Churn: shared **24.00 / 24.00**; private **9.46 / 9.79**.
- Poison: trusted **13.83 / 12.81** with **60** false records accepted; verified **24.00 / 24.00**.
- Memory ignored: **9.98 / 9.58**.
- Memory: 240 signed experiments per salt; coverage replays exactly; chain, tenant, replay, tamper and no-authority probes pass.

## Hypotheses

- **H1_coverage_dividend**: SUPPORTED
- **H2_matches_static_partition**: SUPPORTED
- **H3_churn**: SUPPORTED
- **H4_verify_the_record**: SUPPORTED
- **H5_memory_must_be_read**: SUPPORTED
- **H6_governance**: SUPPORTED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e463-cdm-coverage-dividend-2026-11-28/>
- Auditor: `verify_cdm_offline.py` (re-derives every permutation, pair, task, arm and hypothesis from the revealed salts)
- Generated: 2026-11-28T15:13:03Z

## Limits

- Constructed permutation/pair microcosm; the experiments are exact compositions, not LLM agents.
- The pair behaviours are deterministic from the committed salt; only the coverage policy differs.
- The independent and random arms are uncoordinated by design; a perfect static partition is a reported oracle schedule.
- The sealed tasks are 24 four-step compositions per world; tasks that need a missing half are unsolvable by construction.
- Two salts on one host; external reviewer NOT OBTAINED; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
