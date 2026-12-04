# PGL / E464-G — The promotion gate

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `PROMOTION_GATE_SUPPORTED`.** Seven of seven run hypotheses held.

ABP and DPL taught the colony **which** candidates earned promotion. PGL asks what happens when a
candidate's effect **was real and has ended**. Forty candidates: four material (+0.10), **three
transient** (+0.35 for the first four blocks, then zero), six weak, twenty-seven null. The discovery
ledger promotes every candidate that crosses the exact boundary. The gate issues a **signed promotion
certificate** only if a **fresh 1,024-trial audit** still clears a 0.05 material bar, and redeems it through
the **production single-use JIT capability**.

| per campaign (of 400) | salt 1 | salt 2 |
|---|---|---|
| promotions by the ledger | 6.62 | 6.61 |
| of which **transient** (effect already over) | **3.00** | **3.00** |
| transient promotions **refused** by the gate | **3.00** | **3.00** |
| material **certified** | **3.37** | **3.37** |
| mean fresh-audit effect of certified | **0.0995** | **0.0991** |

**45.4%** and **45.4%** of the colony's promotions would have
installed a rule that no longer works. The gate refuses **1200/1200**
and **1200/1200** of them, refuses every null promotion,
and keeps **3.37** and **3.37** of the four
material improvements.

**Enforcement, ten conditions, one effect.** A valid certificate applies exactly once. A replayed
certificate applies once and is refused the second time. No certificate, a forged signature, an expired
certificate, a stale ledger head, the wrong candidate, a failed fresh audit, a revoked principal and the
wrong tenant are each refused with a typed reason and **zero effects**. The single-use permit is minted and
consumed by the production `cain.jit_capability` issuer.

**128** and **99** signed memory entries in the two audit
campaigns; chain and every signature verify; replay, cross-tenant reads, memory-only authority and a
one-row tamper are refused or detected. **0 model calls**, $0 API.
