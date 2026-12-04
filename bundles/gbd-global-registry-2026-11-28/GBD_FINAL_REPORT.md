# GBD Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**GLOBAL_RUN_REGISTRY_SUPPORTED** (preregistered). Per-root dedup: **128** votes, **100% / 98%** capture.
Global registry: **4** votes, **0%**. Fail-open: **128** votes, **100%**. Fail-closed: availability **0%**.
Partition open: **256** votes, **100%**. Partition merged: **4** votes, **0%**.

## Hypotheses

- **H1_global_dedup_closes_rehoming**: SUPPORTED
- **H2_availability_is_the_price**: SUPPORTED
- **H3_a_partition_that_never_merges_is_two_worlds**: SUPPORTED
- **H4_honest_control_and_registry_cost**: SUPPORTED
- **H5_integrity_and_no_authority**: SUPPORTED
- **H6_limit_consistency_is_the_assumption**: LIMIT_CONFIRMED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/gbd-global-registry-2026-11-28/>
- Auditor: `verify_gbd_offline.py` (re-derives every admitted set, vote, availability and the verdict from the salts)
- Registry drill: {"distinct_first": 4, "admitted": 128, "insert_us": 61.1984824994579, "lookup_us": 13.264032104052603}
- Generated: 2026-11-28T22:13:34Z

## Limits

- Constructed selection microcosm: a run is a 40-trial Bernoulli sample, not a model call; the study measures the registry's effect on evidence, not the research procedures.
- The registry is a real SQLite table with INSERT OR IGNORE on the run id; the campaign's admission is exact over the admitted set, and the drill measures local insert/lookup latency.
- FAIL_OPEN and FAIL_CLOSED model an unavailable registry at the boundary; a real deployment must choose one and measure its availability separately.
- PART_OPEN models two partitions that never merge; PART_MERGE models a merge through the registry. A partition that never merges is two worlds.
- Roots, run ids and receipts are declared and pinned out of band.
- Forty worlds per salt, two salts, one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
