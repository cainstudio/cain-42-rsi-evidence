# E455-M — Derivational self-repair of the governed memory

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `DERIVATIONAL_SELF_REPAIR_SUPPORTED`.** Six of six run hypotheses held.

Four agents share one Ed25519-signed, SHA-256 hash-chained governed memory and contribute every
two-step macro over their own pair of the six primitives. `cetus` owns the action **p4 = (3 4)** and
leaves. Its own records are retracted; the two **cross-agent composites** `p4·p5` and `p5·p4`
survive because a surviving agent had co-signed them.

The colony then runs a bounded experiment — breadth-first search over the behaviours it still has,
depth <= 3 — and finds

> **p4 = p5 ∘ (p4·p5)⁻¹**  (depth 2, 110 expansions)

It re-executes the word on **all 5,040 permutations** and admits it only because the behaviour is
exactly p4. Capability on 24 held-out three-step targets at a depth-3 budget:

| salt | lost | reconstructed | backup | full |
|---|---|---|---|---|
| 1 | 16/24 | **24/24** | 24/24 | 24/24 |
| 2 | 9/24 | **24/24** | 24/24 | 24/24 |

**The boundary is proved, not guessed.** In the parity-blocked family every surviving behaviour is
even, so the closure is exactly **A7 (2,520)**. p4 is odd and therefore cannot be generated. The
colony appends an **abstention** with the proof and claims no recovery. Capability stays at
**1/24** and **2/24**.

The derivation was audited by a second agent; a poisoned derivation claim was rejected by
recomputation; **0 false recoveries**. The store was verified by **four real OS processes** (4
distinct PIDs) appending to one chain. **66** signed entries; **0 model calls**, $0 API.

## Why this matters

A lost capability is not necessarily a lost record. When the action is derivable from what the
governed memory kept, the colony rebuilds it, proves the rebuild exactly and returns to the ceiling.
When it is not, the colony says so and refuses to invent a success. The memory is not a backup disk;
it is a **deductive substrate**.
