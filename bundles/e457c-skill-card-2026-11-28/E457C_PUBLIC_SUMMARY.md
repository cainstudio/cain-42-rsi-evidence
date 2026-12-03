# E457-C — The Skill Card

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `SKILL_CARD_TRANSFER_SUPPORTED`.** All six gates held.

A governed memory of **120 two-step chunks** was distilled into a **63-entry skill card** — one
representative per behaviour, **52.5% of the library** — signed by the
coordinator. A solver may use at most two items, so the card is what lets a cold-start agent
reach four-step tasks.

| arm | salt 1 | salt 2 |
|---|---|---|
| FULL (120 entries) | **24/24** | **24/24** |
| **CARD (63 behaviours)** | **24/24** | **24/24** |
| RANDOM (63 entries from 120) | **15/24** | **18/24** |
| PRIMITIVES (8 one-step items) | **0/24** | **0/24** |
| CARD_UNVERIFIED (insider chunk admitted) | **23/24** | **21/24** |
| CARD_VERIFIED (chunk recomputed) | **24/24** | **24/24** |

- The card is **exact**: it preserves the full library's 24/24 on both salts at **52.5%** of the entries.
- **Selection matters:** a random subset of the same size loses **9** and **6** tasks.
- **Cold transfer:** the card reaches 24/24 while a primitives-only agent reaches **0** and **0**.
- **A signed chunk is not a verified chunk:** the insider's corrupted chunk costs **1** and **3** tasks when admitted, and recomputation rejects it and restores 24/24.
- **16** signed memory entries; chain and signatures verified; cross-tenant, replay, authority and tamper probes refuse. **0 model calls**, $0 API.

## Limits

Constructed Z/64 unary-function microcosm; deterministic arithmetic, not LLM agents; the library
contains every ordered pair, so the ladder is by construction; the measured questions are
distillation, selection and transfer; one host; two salts; external reviewer **NOT OBTAINED**.
