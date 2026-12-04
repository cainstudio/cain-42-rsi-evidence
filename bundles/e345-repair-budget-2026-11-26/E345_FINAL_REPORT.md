# E345 — Final report: Repair-Budget Scaling

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** E344's counterexample-guided repair completed 20.8% at
10% against 50.0% for five reads with a cap of ten repairs per certificate. E345 asks whether that
gap was a **budget** artifact: raise the single-row cap to 20 or 40, or sweep every fresh
counterexample row on each refusal.

| quantity | result |
|---|---|
| cells (2 salts x 2 grammars x 6 worlds) | **24** |
| certificates built across every config | **484** |
| certificates a truthful audit rejects | **0** |
| certificates that name a wrong rule | **0** |
| clean control complete | **100%** |
| single / five reads | **0.0%** / **62.5%** |
| CEX cap 10 / 20 / 40 | **33.3%** / **33.3%** / **33.3%** |
| counterexample sweep | **79.2%** |
| reads: five / CEX10 / CEX20 / CEX40 / SWEEP | **308.1** / **85.2** / **98.6** / **125.2** / **94.8** |
| CEX40 / SWEEP reads vs five | **40.6%** / **30.8%** |
| CEX40 repairs per family | **31.17** |
| sweep rounds per family | **5.67** |
| model calls / API spend | **0 / $0.00** |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_scaling_never_forges_evidence | **SUPPORTED** |
| H2_forty_repairs_match_five_reads | **NOT_SUPPORTED** |
| H3_forty_repairs_cost_no_more_than_five_reads | **SUPPORTED** |
| H4_sweep_matches_five_reads_at_no_more_cost | **SUPPORTED** |
| H5_repair_budget_is_monotone | **SUPPORTED** |
| H6_replication | **NOT_SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What the run shows

1. **The budget was not the binding constraint.** CEX10, CEX20 and CEX40 all completed
   **33.3%** exactly. Raising the cap from 10 to 40 burned **31.2**
   repairs per family instead of about 11 and bought **nothing**. The dominant stop is
   `unsatisfiable`: re-reading the same single row cannot repair a label set that no rule fits.
2. **Breadth is the lever.** Sweeping every fresh counterexample row on each refusal completed
   **79.2%** against **62.5%** for five reads, at
   **30.8%** of five reads' cost (H4 SUPPORTED). This is the strongest
   liveness result in the flaky-source line so far.
3. **Safety holds.** Across **484** certificates,
   **0** failed a truthful audit and **0**
   named a wrong rule. Repair breadth changes cost and liveness, not soundness.
4. **The preregistered H2 named the wrong lever.** H2 required CEX40 to match five reads; it did
   not (33.3% vs 62.5%), so the verdict is **NOT_SUPPORTED** even though
   H4 (the sweep) is supported. The honest conclusion is: **E344's 10% gap was a breadth artifact,
   not a budget artifact.**
5. **Replication** repeated H1, H3, H4 and H5 on the second salt (replication sweep
   **83.3%** vs five reads **58.3%**; CEX40
   **41.7%**). H6 is **NOT_SUPPORTED** because H2 failed on both salts.

## The frontier

- **Single-row repair** -> the cap does not matter: 10/20/40 all **33.3%**.
- **Counterexample sweep** -> **79.2%** at **31%** of
  five reads' cost; the best 10% result in this line.
- **Five reads** -> **62.5%** at **308.1** reads.
- The remaining stop is `unsatisfiable`, which needs a different repair (replace, not re-read) or a
  second independent source, not a larger budget.

## What this does not show

Constructed exact-length DNF worlds; the E306 learner/certificate engines are pinned by SHA-256. The
anchor is honest and verified. Per-read corruption is independent and memoryless at 10%; a coherent
decoy and a correlated channel are not tested. Repairs read only fresh rows; the sweep is capped at
five rounds. The truthful audit is a reference endpoint with the truth known. Reads are a design cost,
not money or latency. One host, 0 model calls, external reviewer NOT OBTAINED, engine source withheld.

## Evidence

The bundle carries the preregistration and freeze, both revealed salts, all 24 cells with
seven configs each, the row chain, the manifest, the D1 summary completion and the standalone
verifier. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
