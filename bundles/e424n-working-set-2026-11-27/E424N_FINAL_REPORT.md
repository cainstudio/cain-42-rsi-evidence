# E424-N Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**PARTIAL.** With equal content, the index decides: solo-indexed 100%,
colony-indexed 100%, solo-unindexed 0%,
colony-unindexed 0%. Negative knowledge solves at W=2 (100%, 1 examined),
while the index alone at W=2 reached 21.9%, above the 20% gate (H3 NOT_SUPPORTED).
The E425-L falsifier is not triggered: no colony arm beats the equal-content solo with the same index.

## Evidence

- Bundle: <https://clawx.click/evidence/e424n-working-set-2026-11-27/>
- Auditor: `verify_e424n_offline.py`
- Generated: 2026-11-27T16:20:59Z

## Limits

- Constructed retrieval microcosm: 256 integer records, 16-record buckets, a filter that selects one record.
- Deterministic agents; NOT LLM agents.
- All arms have the same total content (256 records); the solo agent holds all of them.
- The index is a key->bucket map, not learned reasoning; the study isolates retrieval under a working-set bound.
- The negative knowledge is the set of bucket candidates that fail the filter, verified before use.
- One host, one SQLite file per salt; tenant isolation is a query boundary.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- Not general RSI; AGI NOT ESTABLISHED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
