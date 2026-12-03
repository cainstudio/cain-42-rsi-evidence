# E422-M Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**GOVERNED_MEMORY_EXPERIMENT_COORDINATION_SUPPORTED.** Shared: **8/8** and **8/8**, sealed
**0.9111** / **0.9185**, coverage **240/240**.
Isolated: **4/8** and **5/8**, sealed
**0.7392** / **0.7986**, coverage
**202.0** / **201.6**.
Single: **8/8**, **0.9111**.

## Evidence

- Bundle: <https://clawx.click/evidence/e422m-experiment-coordination-2026-11-27/>
- Auditor: `verify_e422m_offline.py`
- Generated: 2026-11-27T15:16:43Z

## Hypotheses

- H1_coverage: **SUPPORTED**
- H2_needle_primary: **SUPPORTED**
- H3_quality_primary: **SUPPORTED**
- H4_replication: **SUPPORTED**
- H5_coordination_equivalence: **SUPPORTED**
- H6_poison: **SUPPORTED**
- H7_governance: **SUPPORTED**
- H8_external_review: **BLOCKED**

## Limits

- Constructed 240-candidate microcosm with exactly one correct procedure; the needle is designed, not discovered in the world.
- Deterministic in-process agents, not LLM agents; 0 model calls.
- One host; SQLite WAL; tenant isolation is a query boundary, not a separate deployment.
- The shared advantage measured here is coordination (no duplicated trials) at equal budget, not intelligence.
- Study keys are derived from a public seed and establish authorship, not identity.
- External reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
