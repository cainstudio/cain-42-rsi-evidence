# E431-N Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**RETRIEVAL_PIPELINE_COMPOSITION_SUPPORTED.** Under a simultaneous index-omission and store-forgery attack with disjoint honest
replicas, trust fails (0%), union alone fails (0%),
hash alone fails (0%), and union + pinned hash succeeds
(100% split, 100% same). When every index omits,
union+hash fails (0%) and only a full scan succeeds
(100%).

## Evidence

- Bundle: <https://clawx.click/evidence/e431n-retrieval-pipeline-2026-11-27/>
- Auditor: `verify_e431n_offline.py`
- Generated: 2026-11-27T18:08:15Z

## Limits

- Constructed retrieval microcosm: 256 records, 16-record buckets, one prefix match.
- Deterministic replicas; not LLM agents. Liars omit (index) or forge (store) by construction.
- The honest index and the honest store are different replicas in 'split'; that is the point.
- If no replica serves the true payload (allindex), union+hash fails and only a full scan helps; no operator can recreate a payload nobody serves.
- Integrity is not authority: the memory never authorizes.
- One host; 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- Not general RSI; AGI NOT ESTABLISHED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
