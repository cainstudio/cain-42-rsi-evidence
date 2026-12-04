# E358-S — Final report: Surface Convergence

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: SURFACES_CONVERGED.** The E356 name rule and the E357 docket are correct, but a
surface can silently go stale. E358-S checks all four public surfaces three times, 10 s apart.

| quantity | result |
|---|---|
| samples | **3** |
| samples converged | **3 / 3** |
| cainstudio / mcpgate / clawx / huggingface | **3 / 3 / 3 / 3** |
| model calls / API spend | **0 / $0.00** |

## Checks (per surface, per sample)

- homepage **200**, the scoped identity, and the mandatory **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** line;
- the **E356** page and snapshot (`superorganism (candidate)`, `OMEGA-000000370`);
- the **E357** page and snapshot (`DOCKET_VERIFIED`, `OMEGA-000000373`, scope present);
- the **E357 docket block** in the top four homepage evidence blocks;
- the **E356 block** present.

A missing, stale or contradictory surface is a typed failure, never a pass.

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_identity | **SUPPORTED** |
| H2_status | **SUPPORTED** |
| H3_e356 | **SUPPORTED** |
| H4_e357 | **SUPPORTED** |
| H5_top | **SUPPORTED** |
| H6_all_samples | **SUPPORTED** |
| H7_external_review | **BLOCKED** |

## What this shows

1. All four surfaces carry the same scoped identity and status line.
2. The E356 name rule and the E357 docket are live on all four, with the right seals and scope.
3. The E357 docket is at the top (top four, newest-first by seal).
4. No surface is stale at the time of the three samples.

## What this does not show

HTTP surface convergence, not a re-execution of the sealed bundles. A concurrent publish can change a
surface between samples. Three samples 10 s apart catch a stale surface, not a multi-hour outage. The
HF Space root 302-redirects to `/index.html`; the check follows redirects. 0 model calls, one host,
external reviewer NOT OBTAINED, no third-party audit.

## Evidence

The bundle carries the preregistration and freeze, all three samples with every check, the row chain,
the manifest and the standalone verifier. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
