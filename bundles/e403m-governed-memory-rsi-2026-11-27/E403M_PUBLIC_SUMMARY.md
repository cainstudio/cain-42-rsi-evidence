# E403-M — One governed memory, many agents, one bounded self-improvement loop

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `GOVERNED_SHARED_MEMORY_COMPOSITION_SUPPORTED`** (after a disclosed analysis correction; the as-shipped aggregate
reported `NOT_SUPPORTED` because it summed per-kind maxima instead of one
agent's total — the frozen rule is the best single agent).

Four deterministic research agents shared one signed, hash-chained memory. Generation 1 solved 36
two-primitive tasks and recorded verified macros. Generation 2 composed macros owned by **different
agents**. Generation 3 composed a four-primitive compound with a macro owned by another agent.
The sealed test used two committed salts and 24 tasks per salt, with the libraries frozen first.

| measure | salt 1 | salt 2 |
|---|---|---|
| shared sealed solves | **24/24** | **24/24** |
| best isolated agent | **2/24** (borealis) | **6/24** (borealis) |
| primitives-only baseline | **2/24** | **4/24** |

- Shared verified library: **52** entries; isolated agents: **{'atlas': 13, 'borealis': 9, 'cetus': 10, 'draco': 9}**.
- Development loop: shared solved **36/36**, **16/16**, **12/12** across the three generations.
- Poison: **3/3** false macro claims refused, **0** admitted, **3/3** fabricated promotions refused with `MEMORY_HAS_NO_AUTHORITY`; the shared library was unchanged.
- Integrity: **70** signed, hash-chained entries, every signature and link verified.
- **0 model calls**, $0 API.

## What this shows

A single governed memory gives a bounded self-improvement loop **compositional coverage that no
private agent memory has**: tasks that combine macros owned by different agents are solved 24/24
with the shared library and 2/24 and 6/24 by the best isolated agent. Verification, not memory,
admits knowledge; memory is evidence, never authority.

## What it does not show

A constructed microcosm (six examples per task); deterministic in-process agents, not LLM agents;
not general intelligence and **not RSI established**; one host; external reviewer **NOT OBTAINED**.
