# ICE-2 — the heterogeneous portfolio

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: H1, H2, H3 SUPPORTED; H4 PASS.**

## Question

Does an online router over a heterogeneous **DPLL + WalkSAT** portfolio beat either fixed capability
class on sealed SAT and UNSAT families, approaching a dev-selected oracle?

## Sealed result (12 instances per family per salt; 48 per salt)

| salt | FIXED_DPLL | FIXED_WALKSAT | STATIC | **LEARNED** | ORACLE (dev-selected) |
|---|---|---|---|---|---|
| salt1 | 36 | 25 | 29 | 43 | 38 |
| salt2 | 33 | 20 | 25 | 39 | 34 |


- **H1** LEARNED 43/39 vs FIXED_DPLL 36/33: **SUPPORTED**, pooled exact McNemar **p = 0.000977**.
- **H2** LEARNED 43/39 vs FIXED_WALKSAT 25/20: **SUPPORTED**, **p < 1e-6**.
- **H3** LEARNED is within 2 of the dev-selected oracle on both salts: **SUPPORTED** (it is 5/5 above it).
- **H4** no regression against FIXED_DPLL: **PASS**.

## The routing table it learned (identical on both salts)

| family | regime | chosen capability |
|---|---|---|
| sat100 (n=100, r=4.0) | SAT | walksat_05 |
| sat60 (n=60, r=4.0) | SAT | walksat_05 |
| uns50 (n=50, r=4.5) | UNSAT | dpll_occ_balance |
| uns55 (n=55, r=4.6) | UNSAT | dpll_occ_balance |

The organism discovered the **satisfiability boundary** from four dev probes per family: local search
for SAT, systematic search for UNSAT. A single fixed capability cannot cross that boundary — DPLL
times out on the hard SAT family, and WalkSAT can never prove UNSAT.

## Why this matters and what it does not prove

This is the first sealed ICE result where the **routing decision is causally load-bearing**: changing
the choice changes the sealed score by 7–19 instances. It establishes **capability selection and
composition** on a declared heterogeneous portfolio, with a persistent, signed routing table.

It does **not** establish general RSI. The router is a two-probe, two-class rule, the task class is
random 3-SAT, and the oracle is dev-selected. The next step is a portfolio where the router must also
decide **how much to probe** and transfer a **structural signature** to a genuinely different domain.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**