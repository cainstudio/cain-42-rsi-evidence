# KSR-25X — Bridge-disjoint audit of KSR-25 (OMEGA-000001653)

Verdict: **KSR25_GAIN_IS_BRIDGE_REUSE**

KSR-25 dev and sealed depth-3 tasks share the same 8 two-motif bridges. KSR-25X trains each arm exactly as KSR-25 and scores the final library on two sealed depth-3 banks: SHARED (KSR-25's bridges) and DISJOINT (8 bridges never used as a depth-3 bridge in development).

| arm | depth-3 shared | depth-3 disjoint | depth-2 | shared bridges in lib | disjoint bridges in lib |
|---|---|---|---|---|---|
| FROZEN | 0.0967 | 0.0081 | 0.2959 | 0.94 | 0.01 |
| FROZEN_2X | 0.1497 | 0.0122 | 0.3533 | 1.47 | 0.01 |
| SG | 0.3342 | 0.0276 | 0.4465 | 3.84 | 0.05 |
| SG_RANDOM | 0.0154 | 0.0054 | 0.1729 | 0.15 | 0.03 |

| id | contrast | endpoint | mean | MDE80 | p (Holm) | status |
|---|---|---|---|---|---|---|
| X1 | SG - FROZEN | d3_shared | +0.2375 | 0.0388 | 0 | CONFIRMED_DECISION_GRADE |
| X2 | SG - FROZEN | d3_disjoint | +0.0195 | 0.0092 | 2.57e-08 | SIGNIFICANT_BELOW_SESOI |
| X3 | SG - FROZEN_2X | d3_disjoint | +0.0154 | 0.0095 | 6.12e-06 | SIGNIFICANT_BELOW_SESOI |
| X4 | SG - SG_RANDOM | d3_disjoint | +0.0222 | 0.0099 | 7.39e-09 | SIGNIFICANT_BELOW_SESOI |

Trinity: FALSEWORK 4/4 REAL, KEYSTONE 4/4.

Limits: constructed permutation substrate; the disjoint bridge family `(i, i+2)` is one designed choice; deterministic agents (not an LLM); 0 model calls; this audits KSR-25's sealed record, it does not re-execute KSR-25's own salts; no external reviewer.

`AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`
Entity: FIRME AI CORPORATION. Team: Vincent Noriega (founder) and his two co-founders.
