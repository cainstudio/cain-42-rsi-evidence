# E435-X — The real-process memory lifecycle

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `REAL_PROCESS_LIFECYCLE_SUPPORTED`.**

Four real OS-process writers produced **16** and **16** rows with **4 distinct PIDs** on each salt and a valid chain. A fifth process was **SIGKILLed inside an open write**: **0** partial rows, chain valid. The primary was deleted; a new reader was **refused**; the contributors rebuilt **16** rows, chain valid, and solved **24/24**. A tail truncation passed the chain but the **pinned head detected** it on both salts. The pre-committed root certified the erasure on both salts; capability after erasure was **14/24** and **13/24** (the erased field's tasks are gone).

**The finding: the lifecycle laws hold with real OS processes.** Concurrent writers serialize; a killed half-write leaves no row; a deleted primary fails closed and the contributors rebuild it; truncation needs a pinned head; erasure needs a prior commitment.

## Limits
Constructed value-algebra microcosm; deterministic arithmetic, not LLM agents; the kill is SIGKILL inside an open write; the primary deletion is a file unlink; one host; 0 model calls; external reviewer NOT OBTAINED; not general RSI.
