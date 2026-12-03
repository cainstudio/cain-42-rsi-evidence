# RDE-1 — Recursive Discovery Engine

Verdict: `PARTIAL`. Level E: **NOT ESTABLISHED**. RSI: **EXPERIMENTAL**. AGI: **NOT ESTABLISHED**.

## Result

- G0 declared-library search: **0.7630**
- G1 synthesised-mechanism search: **0.9677** (+0.2047, Holm p=3.41e-13)
- G2 lifted meta-search: **0.9776** (+0.0099 vs G1, MDE 0.0695)
- G3 second-order mechanisms: **0.9849** (+0.0172 vs G1)
- Ablation (uniform allocation + same confirmation): **0.7469**
- Random draw from the same extended space: **1.0167**
- Frozen baseline: **0.1021**
- Oracle (best system in the space, per sealed pool): **1.3562** (gap 0.3786)

## What this establishes

1. The declared 64-system architecture saturates at ~0.76 sealed yield. A synthesised mechanism outside that library (uncertainty-driven allocation, fresh confirmation, ranked fallback) reaches ~0.97: a real escape of the architecture.
2. Lifting the elimination mechanism to the meta-search does **not** improve discovery; nor do six second-order mechanisms.
3. A random draw from the same extended space matches or beats the search. The gain is the **mechanism space**, not a better search procedure.

## Controls

Fresh committed salts; disjoint dev/sealed pools; exactly 256 development campaign evaluations per arm; 480 row evaluations per campaign; a mechanism ablation; a random control; two salts; a row-level standalone verifier; 0 model calls.

## Limits

- constructed 40-programme microcosm; not a customer or real-world workload
- the 64 declared systems and the 14 synthesised systems are operator-declared; the winning mechanism is not supplied, but the vocabulary is
- the UCB allocation is a known algorithm family; RDE-1 demonstrates synthesis and selection, not invention ex nihilo
- the mechanism family was authored by the research agent in this session from a measured diagnosis; the CAIN runtime did not invent it autonomously from a mechanism grammar, so Demand 2 is only partially addressed
- deterministic systems, not LLM agents; 0 model calls, $0 API
- record-level verification; the engine source is withheld and not re-executed by the public verifier
- two salts on one host; not an independent reviewer or organisation
- a random draw from the same extended space matched or beat the search, so the gain is attributable to the mechanism space, not to a better search procedure
- the shifted family is a designed distribution shift, not a new domain
- the sealed pool is 6 families per world; the oracle gap of 0.379 shows substantial untested headroom
