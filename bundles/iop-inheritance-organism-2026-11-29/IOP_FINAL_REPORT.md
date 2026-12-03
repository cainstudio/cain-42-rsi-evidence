# IOP-1 — the inheritance organism: one campaign, five generations

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · external review **NOT OBTAINED** · 0 model calls

## The question

Can one governed organism **discover** a capability, **verify** it, **inherit** it in a fresh OS process,
**compose** it with a second inherited capability, **transfer** the result to unfamiliar families, and
**improve the research process** that discovers capabilities — with the whole chain sealed and re-checkable?

## What actually ran

Five generations, each a **separate OS process** (10 distinct PIDs across two salts). The only channel
between them is a **signed, hash-chained capability registry**. Salts were committed by SHA-256 before any
world existed and revealed after the run.

| gen | process | what it did | result |
|---|---|---|---|
| G0 | discover | 10 worlds × 2 source families; fit 4 fixed learners; select on dev, verify sealed | **PARITY3** (dev 0.985/0.998, sealed 1.000) and **TREE2** (dev 0.988 both, sealed 1.000) registered |
| G1 | inherit | 16 fresh parity worlds; trust the inherited capability or fall back | **1.000 vs cold 1.000** at **1.0 fit** vs **4.0** — inheritance is free here |
| G2 | compose | 16 mixed parity/XOR worlds; 20-label probe over inherited members | **router 1.000** vs **best fixed single 0.757 / 0.749**; matches the 4-way cold scan (1.000) |
| G3 | discover by research | 12 XPAR4 + 6 XPAR6 worlds; inherited library fails; blind 8-candidate search vs a Walsh-spectrum diagnosis | blind: **8 fits, 0–33% success**. Guided: **1 fit, 100% success, 1.000 sealed**; the mechanism **WALSH_PARITY** is constructed from the diagnosis and registered |
| G4 | transfer + restart | fresh process loads the registry; PAR3 / XPAR4 / XPAR6 / DNF2 | **inherit 1.000** on all three parity families vs **no-inheritance 0.52–0.53**; DNF2 **0.82 vs 0.86** (declared out of scope and reported as a loss) |

## What the numbers say

- **A limitation was found by measurement, not by design:** every inherited mechanism sat at chance on
  XPAR4/XPAR6 (0.51–0.54 sealed) while the sealed target is solvable.
- **The invented mechanism is real and cheap:** one pass of the Walsh spectrum showed that the target is a
  single parity character; constructing a learner from that diagnosis solved **1.000** where eight
  library candidates did not, at **1 candidate evaluation instead of 8**.
- **Matched-budget control fails:** a blind search allowed one evaluation reaches dev **0.433–0.500** and
  succeeds on **0%** of worlds, so the gain is the *diagnosis*, not a warmed-up search.
- **The inheritance is load-bearing:** the transferred capability is only available because G3 registered
  it; the no-inheritance control scores **~0.53** on the same sealed worlds.
- **Negative transfer is measured:** forcing the parity capability onto XOR worlds scores **0.48–0.51**,
  so the router is what protects the colony, not the prior alone.
- **Governance fails closed:** a tampered registry and a forged signature are both refused by the same
  verifier that gates inheritance; two reloads are byte-identical; the G4 process reads exactly the head
  G3 produced.

## Honest history: three campaigns, one amendment

- **Campaign A (v1, `artifacts/iop/v1/`)** ran on two salts. Salt 2 supported every hypothesis; **salt 1
  missed**: one world's second Walsh coefficient reached 0.383 against an absolute 0.35 cut-off, the
  diagnosis fell back to the blind library, and the success rate was 0.917 instead of ≥0.95. Campaign A is
  published **NOT_SUPPORTED** and is not rewritten.
- **Campaign B (v1b)** repeated the same code on two fresh salts and passed both.
- **Amendment A1** (`IOP_PREREGISTRATION_AMENDMENT_A1.json`, written before the amended run) replaced the
  absolute cut-off with a **relative dominance test** (`|top| ≥ 0.75` and `|top| ≥ 2.5·|second|`) and left
  every hypothesis threshold unchanged.
- **Campaign C (this record)** ran A1 on two further fresh salts: **all nine gated hypotheses supported on
  both salts**.

## What this does not establish

- Not AGI, and **not established recursive self-improvement**: one improved research process was tested,
  with no longitudinal meta-generation.
- Not an external benchmark: the families are **constructed**, and the mechanism library is
  operator-authored. The organism selected base mechanisms and **constructed WALSH_PARITY from a measured
  spectral diagnosis**; it did not invent a new inductive bias outside that diagnosis.
- Not third-party reproduction: the registry and bundle are signed with a **study key** (integrity, not
  external identity), and the verifier is **record-level** — it recomputes data, predictions and
  arithmetic from the revealed salts but does not re-fit the models.
- DNF2 is outside every inherited class and is **reported as a loss**, not hidden.
