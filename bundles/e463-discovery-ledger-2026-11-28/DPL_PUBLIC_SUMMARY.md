# DPL / E463-D — The discovery ledger

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `DISCOVERY_LEDGER_SUPPORTED`.** Eight of eight run hypotheses held.

Forty agents share one governed memory over forty candidates: **four material improvements** (+0.10 per
trial), six weak (+0.03) and thirty nulls. Every arm sees the same committed data and the same
**160-block** budget, and every arm uses the **same exact sequential boundary**, so the family-wise error
is controlled in all of them. The only difference is what the colony does after a discovery.

| arm | material found (of 4) | null promotions | blocks used |
|---|---|---|---|
| stop at the first winner (ABP) | **0.97** · **0.96** | 0.8% · 0.8% | 57 · 56 |
| **keep spending, promote every earner** | **3.30** · **3.34** | 2.6% · 2.1% | 109 · 109 |
| pilot, then concentrate on eight | 2.85 · 2.91 | 2.1% · 1.9% | 128 · 128 |
| oracle (upper bound) | 4.00 · 4.00 | 0.0% · 0.0% | — |

**The single-winner policy abandons 64% and
65% of its experiments.** It finds **0.97**
and **0.96** of the four real improvements. Continuing to spend and promoting
every candidate that earns its own evidence finds **3.30** and
**3.34** — **3.4×**
and **3.5×** — at a null promotion rate of
**2.6%** and **2.1%**, inside the 5% target.
**99%** and **99%** of
campaigns surface at least two material improvements.

**The refinement loses.** A pilot-and-concentrate policy finds
**2.85** and **2.91** — fewer than the simple
continue policy — and spends **128** blocks to do it. The lever is not a
cleverer allocation; it is not stopping.

Held-out effect of continue-arm promotions: **0.0938** and
**0.0940** on 1,024 fresh trials per promoted rule.
**109** and **118** signed entries in the two fully governed audit
campaigns; chain and every signature verify; replay, cross-tenant reads, memory-only authority and a
one-row tamper are refused or detected. **0 model calls**, $0 API.
