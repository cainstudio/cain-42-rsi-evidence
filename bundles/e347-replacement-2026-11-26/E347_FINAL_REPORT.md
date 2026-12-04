# E347 — Final report: Replacement, Not Re-reading

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** E345's counterexample sweep reached 79.2% at 10%; the
remaining stops were `unsatisfiable` (5/24 on this fresh salt) and `other_rule`. Re-reading a row
whose value is consistently wrong cannot repair a label set that no rule fits. E347 tests replacing
the suspect fresh row with a new one.

| quantity | result |
|---|---|
| cells (2 salts x 2 grammars x 6 worlds) | **24** |
| certificates built across every config | **471** |
| certificates a truthful audit rejects | **0** |
| certificates that name a wrong rule | **0** |
| clean control complete | **100%** |
| single / five reads | **0.0%** / **79.2%** |
| sweep / replacement / sweep+replacement | **79.2%** / **66.7%** / **83.3%** |
| reads: five / sweep / replacement / mixed | **266.0** / **76.4** / **75.1** / **79.2** |
| mixed / sweep reads | **1.037x** |
| unsatisfiable stops: sweep / mixed | **5** / **2** |
| mixed sweeps / replacements per family | **3.83** / **1.29** |
| model calls / API spend | **0 / $0.00** |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_replacement_never_forges_evidence | **SUPPORTED** |
| H2_replacement_beats_sweep | **NOT_SUPPORTED** |
| H3_replacement_costs_at_most_a_quarter_more | **SUPPORTED** |
| H4_replacement_alone_is_competitive | **NOT_SUPPORTED** |
| H5_replacement_removes_unsatisfiable_stops | **NOT_SUPPORTED** |
| H6_replication | **NOT_SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What the run shows

1. **Safety holds.** Across **471** certificates,
   **0** failed a truthful audit and **0**
   named a wrong rule. Replacement changes evidence selection, not soundness.
2. **Replacement is a small complement, not a fix.** The mixed policy completed
   **83.3%** against **79.2%** for the sweep: **+4.2
   points**, below the preregistered **+10**. It cost **1.037x**
   the sweep's reads.
3. **Replacement alone is worse.** It completed **66.7%**, **12.5
   points** below the sweep (H4 NOT_SUPPORTED). Re-reading is still the main mechanism.
4. **Two unsatisfiable stops remain.** The mixed policy cut them from **5**
   to **2**, above the preregistered **≤1** (H5 NOT_SUPPORTED). The
   residual is not primarily a bad-row problem; it needs a different evidence source or a different
   grammar, not more of either policy.
5. **Replication** shows the same direction: sweep **58.3%**, mixed
   **66.7%**, five reads **75.0%**
   (H6 NOT_SUPPORTED because H2/H4/H5 failed).

## The frontier

- **Sweep** -> **79.2%** at **76** reads.
- **Sweep + replacement** -> **83.3%** at **79**
  reads: a small gain, not the predicted leap.
- **Replacement alone** -> **66.7%** at **75** reads.
- **Five reads** -> **79.2%** at **266** reads.
- The remaining `unsatisfiable` rows need a second independent source, a replacement grammar, or a
  restart from a fresh world — not a larger budget or a different suspect.

## What this does not show

Constructed exact-length DNF worlds; the E306 learner/certificate engines are pinned by SHA-256. The
anchor is honest and verified. Per-read corruption is independent and memoryless at 10%; a coherent
decoy and a correlated channel are not tested. The suspect row is quarantined, not returned; sweeps
are capped at five and replacements at ten. The truthful audit is a reference endpoint with the truth
known. Reads are a design cost, not money or latency. One host, 0 model calls, external reviewer NOT
OBTAINED, engine source withheld.

## Evidence

The bundle carries the preregistration and freeze, both revealed salts, all 24 cells with
six configs each, the row chain, the manifest, the D1 summary correction and the standalone verifier.
AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
