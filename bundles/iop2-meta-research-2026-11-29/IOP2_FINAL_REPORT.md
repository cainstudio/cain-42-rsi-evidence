# IOP-2 — the meta-research ladder, competing lineages, and the collective boundary

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · external review **NOT OBTAINED** · 0 model calls

## The question

Can the **process that improves the research process** be improved again — and does the colony see a
collective advantage? Three constructed families, each requiring a different mechanism, were chosen so that
no single inherited mechanism solves them all:

| family | structure | mechanism that solves it |
|---|---|---|
| PAR4 | parity of 4 features | spectral character (inherited from IOP-1) |
| DNF2 | OR of two 3-literal conjunctions | two-term cover |
| XORPARAND | parity of 3 **XOR** a conjunction of 2 | composition of the two constructions |

Every policy has the **same budget: 4 mechanism evaluations per task**. A meta-operator may only append a
mechanism from a declared ladder (`TERM2`, `COMPOSE`), may only use **development** tasks, and must accept
by a fixed rule. Sealed tasks are touched once, after a lineage freezes.

## What ran

Three meta-generations × two competing meta-operators × two salts, each generation a **separate OS process**
(18 processes), with policies carried in a signed, hash-chained registry. Then a sealed evaluation and a
collective-routing comparison.

## Measured (sealed, 12 tasks per family, 36 per salt)

| | BASE | after meta 1 | after meta 2 | meta 3 |
|---|---|---|---|---|
| **salt 1 coverage** | 0.361 | 0.667 | **1.000** | 1.000 (no change) |
| **salt 1 by family** | PAR4 1.00 / DNF2 0.08 / – | PAR4 / DNF2 / – | PAR4 / DNF2 / XOR | plateau |
| **salt 2 coverage** | 0.333 | 0.667 | **1.000** | 1.000 (no change) |
| **salt 2 by family** | PAR4 1.00 / DNF2 0.00 / – | PAR4 / DNF2 / – | PAR4 / DNF2 / XOR | plateau |

- **RSI-1 (capability):** final coverage rises **+0.639 / +0.667** over the base policy, with no family losing more than 0.05.
- **RSI-2 (research process):** the meta-operator, using only development failures, appends a mechanism and raises development coverage by **+0.333** in the first generation on both salts.
- **Cumulative meta:** the second application appends the *composition* capability and adds a genuinely unseen family: **+0.333 sealed** on both salts.
- **Efficiency:** adding `TERM2` **lowered** mean evaluations per task from 2.22→1.75 and 2.00→1.50, because the new mechanism succeeds before the fallbacks are exhausted; the second step costs 2.0 evaluations.
- **RSI-3 (improve the improver): NOT SUPPORTED.** The two competing meta-operators (greedy and cost-aware) produce **identical** sealed coverage on both salts, and the third meta-generation changes nothing. That is a **plateau**, not compounding, and it is published as one.
- **Collective:** four specialists with one mechanism each, routed by a 20-label probe over a shared registry, cover **1.000 / 1.000** of sealed tasks against **0.333** for the best fixed single specialist. A single agent holding all four mechanisms reaches the same **1.000 / 1.000** — **content parity**, exactly the E425-L/E426-C result.

## What this establishes

On this constructed class, a **research policy** was improved twice from its own development failures:
the first step added a term learner (new family covered), the second added a **composition** of the two
earlier capabilities (another new family covered), at equal per-task budget and with an efficiency gain.
Inheritance was load-bearing: the base policy covers one family, the final policy covers all three.

## What it does not

- Not AGI and **not established recursive self-improvement**: the meta-operator is the *same* object in every
  generation, so this is **cumulative level-2 iteration**, not proof that the improvement process improved.
  The relabel from the preregistered "third-order" wording is recorded in `IOP2_PREREGISTRATION_AMENDMENT_A1.json`.
- The ladder is **operator-declared**; the organism selects, verifies, composes and transfers, it does not
  invent an arbitrary mechanism.
- Constructed families, one host, study keys, record-level verifier (it re-derives data, predictions and
  arithmetic; it does not re-fit the models).
- Collective advantage is **access to content**, not a higher ceiling; a single all-content agent equals it.
- No external reviewer has seen IOP-2.
