# OSR — open-set governed routing: agents join, retire, and lie

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `OPEN_SET_ROUTING_SUPPORTED`.** The colony's roster is no longer fixed. An unseen
six-term family appears, a true specialist (`A6`) joins beside an impostor (`A7`) that signs a
**false** competence claim, and the F3 specialist (`A3`) retires. One governed memory carries every
verified attempt; the policy must decide **who is in the colony and what they can do**.

| Phase 2 (of 1,000 task attempts) | salt 1 | salt 2 | F4 s1 | F4 s2 | F3 s1 | F3 s2 |
|---|---|---|---|---|---|---|
| ORACLE (true matrix and roster) | 870 | 851 | 185 | 175 | 110 | 126 |
| **OPEN (verified admission, detected retirement)** | **861** | **829** | **185** | **175** | **108** | **111** |
| COLD (re-learns the roster from scratch) | 827 | 798 | 177 | 167 | 98 | 103 |
| CLOSED (never admits, never retires) | 718 | 669 | 82 | 41 | 62 | 78 |
| TRUST (admits the signed claim) | 691 | 669 | 15 | 15 | 108 | 111 |
| STATIC (frozen Phase-1 map) | 652 | 636 | 15 | 8 | 62 | 78 |

- **Open-set membership is worth 143 / 160 tasks** over a colony that never
  admits the newcomer and never retires the specialist (861 / 829 vs 718 / 669).
- **A verified probe beats a signed claim by 170 / 160 tasks.** TRUST routes the
  unseen family to the impostor because it claims **0.99**; OPEN probes and routes to the agent that
  actually solves **10 of 12** ({'A6': 12, 'A7': 0} salt 1; {'A6': 10, 'A7': 0} salt 2).
- **Retirement is detected, not announced.** OPEN spends **3** and
  **3** attempts on the departed agent and then recalibrates; CLOSED spends
  **120** and **167**.
- **The newcomer is admitted and used every mission** (F4 share on A6 = **1.0** on salt 1,
  **1.0** on salt 2) — no false admission of A7.
- **Open-set routing reaches 99.0% / 97.4% of the oracle.**
- **A cold colony is a strong control** (827 / 798); OPEN's advantage is against closed-world and
  claim-trusting colonies, and it is **+34 / +31** over re-learning here. We report that honestly.

**Probe cost:** OPEN **108 / 108** attempts (24 admission + 84 recalibration per salt),
counted **outside** the 1,000 task attempts, so every arm has the same task budget.
**Governance:** 1471 signed entries per OPEN memory per salt, every chain and
signature verified; replay refused; tamper detected; **no authority from memory**.

**0 model calls**, $0 API, two committed salts, six arms.

## What this adds

The organism now handles a roster that **opens and shrinks**. It detects a family it has never seen,
admits a specialist from evidence rather than from a claim, and retracts an agent that has left —
from one signed governed memory. A signed claim is authorship, not competence; a verifier is what
turns a claim into a route.

## Limits

Constructed microcosm; a task outcome is a deterministic competence draw, so the study measures
**routing, not solver quality**; agents are deterministic with a declared matrix, **not LLM agents**;
the retirement and the roster change are designed; CLOSED and STATIC are deliberately closed-world
baselines; the 12-probe round cannot resolve a thin 0.45-vs-0.30 gap reliably (salt 1 picked the
wrong backup); two salts on one host; **not general RSI**; external reviewer **NOT OBTAINED**.
