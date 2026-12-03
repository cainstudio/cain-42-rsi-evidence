# E403-M Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**GOVERNED_SHARED_MEMORY_COMPOSITION_SUPPORTED.** Shared memory solved **24/24** sealed tasks on both salts. The best single isolated
agent solved **2/24** and **6/24**. A primitives-only
depth-3 search solved **2/24** and **4/24** (six examples admit rare
collisions, disclosed). Development: 36/36 generation-1, 16/16
generation-2, 12/12 generation-3.

The poison agent wrote three false macro claims (claimed behavior differed from the actual
composition on the six examples) and three fabricated promotions. Admission recomputed every claim:
**0/3** admitted, **3/3** promotions refused with `MEMORY_HAS_NO_AUTHORITY`, library unchanged.
All **70** entries verified and chained.

## Analysis correction (do not hide)

As shipped, the isolated aggregate summed the maximum generation-2 count and the maximum
generation-3 count, which can be achieved by different agents. It reported **7/24**
on salt 2 and `NOT_SUPPORTED`. The frozen hypothesis is about the **best isolated
agent** (one agent's total), which is **6/24**, so H6 is SUPPORTED and the
corrected verdict is **GOVERNED_SHARED_MEMORY_COMPOSITION_SUPPORTED**. No raw row, salt, task, library or threshold changed;
`E403M_ANALYSIS_CORRECTION.json` carries both.

## Evidence

- Bundle: <https://clawx.click/evidence/e403m-governed-memory-rsi-2026-11-27/>
- Auditor: `verify_e403m_offline.py`
- Generated: 2026-11-27T12:20:25Z

## Limits

- A constructed microcosm: 17 values, six unary primitives, 36 two-primitive macros.
- Agents are deterministic in-process research agents with study-derived Ed25519 keys; they are not LLM agents.
- The shared library supplies compositional coverage; this is not general intelligence or RSI established.
- One host, one tenant; admission recomputes every claim, but the store is SQLite, not a distributed service.
- 0 model calls, $0 API; external reviewer NOT OBTAINED; no third-party audit.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
