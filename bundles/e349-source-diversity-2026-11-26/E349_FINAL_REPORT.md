# E349 — Final report: Source Diversity

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** The flaky-source line ends with a residual unsatisfiable
set that more reads, a larger repair budget and replacement all fail to remove. E349 tests whether
an independent second source beats repeated reads from the first, and whether a dual-source sweep
reduces the residual.

| quantity | result |
|---|---|
| cells (2 salts x 2 grammars x 6 worlds) | **24** |
| certificates built across every config | **435** |
| certificates a truthful audit rejects | **0** |
| certificates that name a wrong rule | **0** |
| clean control complete | **100%** |
| single / five reads | **0.0%** / **54.2%** |
| dual / dual+sweep | **12.5%** / **91.7%** |
| sweep | **87.5%** |
| reads: five / dual | **238.8** / **90.9** (**38.1%**) |
| reads: sweep / dual+sweep | **85.8** / **149.5** (**174.34%**) |
| unsatisfiable stops: sweep / dual+sweep | **2** / **1** |
| model calls / API spend | **0 / $0.00** |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_source_diversity_never_forges_evidence | **SUPPORTED** |
| H2_dual_beats_five_reads | **NOT_SUPPORTED** |
| H3_dual_costs_no_more_than_five_reads | **SUPPORTED** |
| H4_dual_sweep_beats_sweep | **NOT_SUPPORTED** |
| H5_dual_sweep_removes_unsatisfiable_stops | **SUPPORTED** |
| H6_replication | **NOT_SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What the run shows

1. **Source diversity alone is worse than five reads.** DUAL completed **12.5%**
   against **54.2%** for five reads, at **38.1%** of the
   reads. The per-label error rate matters more than independence: a dual sample is about 2.8% wrong
   per label, five reads about 0.86%, and the builder's uniqueness guard is sensitive to that
   difference. H2 is NOT_SUPPORTED.
2. **Diversity is a complement for the residual, not a replacement for repetition.** DUAL_SWEEP
   completed **91.7%** against **87.5%** for the sweep:
   **+4.2 points**, below the preregistered **+10**, at
   **1.74x** the reads (H4 NOT_SUPPORTED).
3. **It does reduce the unsatisfiable residual.** The dual sweep cut unsatisfiable stops from
   **2** to **1** (H5 SUPPORTED). This is the
   one place diversity pays: as a targeted second source for the rows the first source cannot settle.
4. **Safety holds.** Across **435** certificates,
   **0** failed a truthful audit and **0**
   named a wrong rule.
5. **Replication** shows the same direction: five **66.7%**, dual
   **8.3%**, sweep **91.7%**, dual+sweep
   **100.0%**. H6 is NOT_SUPPORTED because H2 and H4 failed.

## The frontier

- **Five reads** -> **54.2%** at **239** reads.
- **Dual** -> **12.5%** at **91** reads: cheap but too noisy.
- **Sweep** -> **87.5%** at **86** reads.
- **Dual+sweep** -> **91.7%** at **150** reads: the
  best liveness and the lowest residual, at a cost that is not worth it as a default.
- **The law:** repetition lowers the per-label error; diversity lowers the residual when the error is
  a property of the source. Use diversity as a targeted second source, not as a replacement for
  reads.

## What this does not show

Constructed exact-length DNF worlds; the E306 learner/certificate engines are pinned by SHA-256. The
anchor is honest and verified. A, B and C are independent deterministic flip channels at 10%; a
correlated source and a coherent decoy are not tested. A dual sample costs two reads on agreement and
three on disagreement. Sweeps are capped at five per certificate. The truthful audit is a reference
endpoint with the truth known. Reads are a design cost, not money or latency. One host, 0 model calls,
external reviewer NOT OBTAINED, engine source withheld.

## Evidence

The bundle carries the preregistration and freeze, both revealed salts, all 24 cells with
six configs each, the row chain, the manifest, the D1 summary completion and the standalone verifier.
AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
