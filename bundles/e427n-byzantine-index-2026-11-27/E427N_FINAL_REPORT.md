# E427-N Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**BYZANTINE_INDEX_UNION_SUPPORTED.** Trusting one lying replica fails (0%); a majority of three
recovers one liar (100%) and fails two (0%); the union
of the three buckets recovers two liars (100%) at 8.6
candidates examined, against 105.6 for a full scan.

## Evidence

- Bundle: <https://clawx.click/evidence/e427n-byzantine-index-2026-11-27/>
- Auditor: `verify_e427n_offline.py`
- Generated: 2026-11-27T16:33:58Z

## Limits

- Constructed retrieval microcosm: 256 records, 16-record buckets, one filter match.
- Deterministic replicas; not LLM agents. Replicas lie by omission or by injecting decoys.
- Liars are the first 1 or 2 of 3 replicas; the honest replica is always one (no all-liar case).
- Union restores completeness because one honest replica keeps the record; it does not restore truth about which record is correct.
- One host; 0 model calls; external reviewer NOT OBTAINED; no third-party audit.
- Not general RSI; AGI NOT ESTABLISHED.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
