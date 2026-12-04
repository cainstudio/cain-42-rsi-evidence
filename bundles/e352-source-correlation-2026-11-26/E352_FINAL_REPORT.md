# E352 — Final report: Source Correlation

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** E349's dual source assumed independent A, B and C.
E352 closes that gap: source B copies A's bit with probability rho, otherwise it is independent.
At rho=1 the second source carries no new information.

| quantity | result |
|---|---|
| cells (2 salts x 2 grammars x 6 worlds) | **24** |
| certificates built across every config | **380** |
| certificates a truthful audit rejects | **0** |
| certificates that name a wrong rule | **0** |
| single / five reads | **0.0%** / **50.0%** |
| dual rho=0 / 50% / 100% | **4.2%** / **0.0%** / **0.0%** |
| counterexample sweep | **70.8%** |
| reads: five / dual r0 / r50 / r100 | **282.1** / **83.8** / **46.1** / **36.0** |
| dual r0 / five reads | **29.7%** |
| model calls / API spend | **0 / $0.00** |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_correlation_never_forges_evidence | **SUPPORTED** |
| H2_correlation_is_monotone | **SUPPORTED** |
| H3_full_correlation_collapses_diversity | **NOT_SUPPORTED** |
| H4_sweep_is_unaffected_by_correlation | **SUPPORTED** |
| H5_independent_dual_costs_no_more_than_five | **SUPPORTED** |
| H6_replication | **NOT_SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What the run shows

1. **Independence is already fragile.** The independent dual completed **4.2%** at
   **29.7%** of five reads' cost. Its per-label error (about 2.8%)
   is still too high for the builder's uniqueness guard.
2. **Correlation collapses the little diversity left.** rho=50% and rho=100% both completed
   **0%** (H2 monotone direction held, but **H3's 10-point collapse gate failed on a 4.2-point
   floor**). There was almost nothing left to lose.
3. **The sweep is unaffected.** It uses one source and repairs breadth: **70.8%**
   against **0.0%** for the fully correlated dual (H4 SUPPORTED).
4. **Safety holds.** Across **380** certificates,
   **0** failed a truthful audit and **0**
   named a wrong rule.
5. **Replication** shows the same floor: r0 **8.3%**, r50/r100 **0%**,
   five **50.0%**, sweep **83.3%**. H6 is
   NOT_SUPPORTED because H3 failed.

## The frontier

- **Single read** -> **0%**.
- **Independent dual** -> **4.2%** at **30%** of
  five reads: cheap, but too noisy.
- **Correlated dual** -> **0%** at rho=50% and rho=100%: diversity is only as good as its independence.
- **Five reads** -> **50.0%**.
- **Counterexample sweep** -> **70.8%**: the robust mechanism, and correlation-free by
  construction.

## What this does not show

Constructed exact-length DNF worlds; the E306 learner/certificate engines are pinned by SHA-256. The
anchor is honest and verified. Correlation is modelled as B copying A's bit with probability rho; a
shared error and a shared truth are the same event at the bit level. A correlated *decoy* adversary and
a network-correlated failure are not tested. The truthful audit is a reference endpoint with the truth
known. Reads are a design cost, not money or latency. One host, 0 model calls, external reviewer NOT
OBTAINED, engine source withheld.

## Evidence

The bundle carries the preregistration and freeze, both revealed salts, all 24 cells with
seven configs each, the row chain, the manifest, the D1 summary completion and the standalone verifier.
AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
