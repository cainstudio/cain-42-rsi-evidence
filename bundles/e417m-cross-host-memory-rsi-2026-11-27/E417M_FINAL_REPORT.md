# E417-M Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**CROSS_HOST_GOVERNED_MEMORY_RSI_SUPPORTED.** The shared log solved **24/24** and
**24/24** sealed cross-host tasks; the best single host's
private view solved **6/24** and **6/24**; a
primitives-only depth-3 baseline solved **3/24** and **3/24**. The two
host logs were byte-identical (sha256 `956eead3b41cb638985c5a8c6d795b1f7bc3b4b2ff14d9ff386ad1dfa1da5e7b`). All
**70** entries verified. Poison: **0/3** admitted, **3/3** promotions
refused. An unreachable remote append was refused with no local row.

## Evidence

- Bundle: <https://clawx.click/evidence/e417m-cross-host-memory-rsi-2026-11-27/>
- Auditor: `verify_e417m_offline.py`
- Generated: 2026-11-27T12:59:12Z

## Limits

- Two hosts in one administrative domain; SSH append with no distributed transaction.
- The remote append must succeed before the local commit; a failed write is refused.
- Solves are computed in one process from each verified view; the memory boundary is real, the CPU location is not measured.
- Constructed microcosm (1009 values, six unary primitives, six examples per task); deterministic agents, not LLM agents.
- 0 model calls; external reviewer NOT OBTAINED; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
