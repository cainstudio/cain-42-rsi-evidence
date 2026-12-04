# E344 — Final report: Refusal-Guided Re-reading

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** E343-X showed that a per-read flaky source refuses
rather than forges, but at 10% per-read corruption one read never completes a family and five reads
reach only 45.8%. Re-reading every label is wasteful: most rows are not load-bearing. E344 asks
whether the refusal itself can point at the row to re-read.

| quantity | result |
|---|---|
| cells (2 salts x 2 grammars x 6 worlds) | **24** |
| certificates built across every config | **529** |
| certificates a truthful audit rejects | **0** |
| certificates that name a wrong rule | **0** |
| clean control complete | **100%** |
| 5%: single / three reads / counterexample | **4.2%** / **54.2%** / **79.2%** |
| 5% reads: three reads / counterexample | **160.4** / **80.2** (**50.0%**) |
| 10%: single / five reads / counterexample | **0.0%** / **50.0%** / **20.8%** |
| 10%: last-row / all-rows repair | **0.0%** / **0.0%** |
| 10% reads: five / counterexample | **253.3** / **88.1** (**34.8%**) |
| 10% mean repairs per family (CEX) | **11.33** |
| model calls / API spend | **0 / $0.00** |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_rereading_never_forges_evidence | **SUPPORTED** |
| H2_counterexample_restores_10pct_liveness | **NOT_SUPPORTED** |
| H3_counterexample_is_cheaper_than_five_reads | **SUPPORTED** |
| H4_counterexample_is_cheaper_than_three_reads_at_5pct | **SUPPORTED** |
| H5_the_counterexample_row_is_the_right_target | **SUPPORTED** |
| H6_replication | **NOT_SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What the run shows

1. **The builder never forged evidence.** Across **529** certificates,
   **0** failed a truthful audit and **0** named
   a wrong rule (H1 SUPPORTED). Targeted re-reading changes cost, not soundness.
2. **At 5%, the counterexample repair dominates.** It completed **79.2%** of cells against
   **54.2%** for reading every label three times, at **50%**
   of the reads (H4 SUPPORTED). The refusal is a better guide than blind redundancy.
3. **At 10%, the repair is cheap but insufficient.** It completed **20.8%** against
   **50.0%** for five reads, at **35%** of the reads. H3
   (cost) SUPPORTED, **H2 (liveness) NOT_SUPPORTED**, and the preregistered verdict is
   **NOT_SUPPORTED**.
4. **The row choice is the mechanism.** At 10%, the counterexample repair reached
   **20.8%** while repairing the most recent row (LAST) reached **0.0%**
   and cycling the fresh rows (ALL) reached **0.0%** (H5 SUPPORTED). Where you re-read
   matters, not just that you re-read.
5. **The 10% repair budget is exhausted.** CEX used **11.33** repairs per family on
   average with a cap of 10 per certificate; many families ended `unsatisfiable` or `budget`, so the
   next lever is a larger or smarter repair schedule, not a different row choice.
6. **Replication** repeated H1, H3, H4 and H5 on the second salt (replication 5%: CEX
   **91.7%** vs THREE **58.3%**; 10%: CEX
   **25.0%** vs FIVE **66.7%**). H6 is
   **NOT_SUPPORTED** because H2 failed on both salts.

## The frontier

- **5% flakiness** -> re-read the counterexample row: **79.2%** at half the reads of three.
- **10% flakiness** -> five reads are still the liveness choice (**50.0%**); the
  counterexample repair is **20.8%** at **35%** of the reads.
- **Row choice** -> counterexample **20.8%**, last row **0.0%**, all rows
  **0.0%**.

## What this does not show

Constructed exact-length DNF worlds; the E306 learner/certificate engines are pinned by SHA-256. The
anchor is honest and verified. Per-read corruption is independent and memoryless; a coherent decoy and a
correlated channel are not tested. The repair reads only fresh rows and stops at ten repairs per
certificate. The truthful audit is a reference endpoint with the truth known. Reads are a design cost,
not money or latency. One host, 0 model calls, external reviewer NOT OBTAINED, engine source withheld.

## Evidence

The bundle carries the preregistration and freeze, both revealed salts, all 24 cells with nine
configs each, the row chain, the manifest, the D1 reporting correction and the standalone verifier. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
