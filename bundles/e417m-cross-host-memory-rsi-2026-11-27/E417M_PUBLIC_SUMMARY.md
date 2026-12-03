# E417-M — One governed memory across two hosts, one bounded self-improvement loop

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `CROSS_HOST_GOVERNED_MEMORY_RSI_SUPPORTED`.**

Four agents were split across two hosts (`atlas`/`borealis` local; `cetus`/`draco` on
45.76.169.191). Every memory write was signed, hash-chained, appended to the remote log over SSH,
and only then committed locally; the two logs were **byte-identical**. The loop learned 36
verified macros, composed macros owned by agents on **different hosts**, then composed a
cross-host compound. A remote insider (`mallory`) poisoned the log.

| measure | salt 1 | salt 2 |
|---|---|---|
| shared log | **24/24** | **24/24** |
| best single host (its two agents) | **6/24** (local) | **6/24** (remote) |
| primitives-only baseline | **3/24** | **3/24** |

- Shared verified library **52** entries; each host's private view **18** / **18**.
- **70** signed entries; both host logs identical (`956eead3b41cb638…`).
- **3/3** false macros refused, **0** admitted; **3/3** fabricated promotions refused; library unchanged.
- Fail-closed: a write to an unreachable remote path was refused and added **no local row**.
- **0 model calls**, $0 API.

## What this shows

The capability is available **only because the governed memory crosses the host boundary**: the
shared log solves 24/24 and 24/24, while the best host's
private view solves 6/24 and 6/24. Memory is evidence, never authority.

## What it does not show

Constructed microcosm; deterministic agents, not LLM agents; solves are computed in one process
from each verified view (the memory boundary is real, CPU location is not measured); two hosts in
one administrative domain; **not general RSI**; external reviewer **NOT OBTAINED**.
