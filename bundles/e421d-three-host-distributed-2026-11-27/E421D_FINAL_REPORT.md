# E421-D Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**THREE_HOST_DISTRIBUTED_VERIFIED_RSI_SUPPORTED.** Shared governed library **24/24** and
**24/24**; best single host **5/24** and
**5/24**; baseline **5/24** and **3/24**.
Three hosts evaluated the sealed batch as real OS processes; the 2-of-3 quorum detected a corrupted
report and a forged program without changing the honest count. Every claim was admitted only after a
different host re-executed it; the insider's three signed false claims were refused. The chain is
valid and all three memory logs are byte-identical.

## Evidence

- Bundle: <https://clawx.click/evidence/e421d-three-host-distributed-2026-11-27/>
- Auditor: `verify_e421d_offline.py`
- Generated: 2026-11-27T14:18:32Z

## Limits

- Three hosts in one administrative domain (the same operator's VPSs); not an independent party.
- Remote compute is a real separate OS process (different machine-id) but the operator controls all three hosts.
- The memory is a local SQLite chain replicated to two remote JSONL logs; no distributed transaction, no consensus on the log.
- The 2-of-3 agreement protects against one faulty reporter, not against two colluding hosts.
- Constructed microcosm (1009 values, six unary primitives, six examples per task); deterministic agents, not LLM agents.
- 0 model calls; external reviewer NOT OBTAINED; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
