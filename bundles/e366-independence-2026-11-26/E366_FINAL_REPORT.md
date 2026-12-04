# E366 — Final report: The Independence Assumption of the Quorum Law

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: INDEPENDENCE_ASSUMPTION_CONFIRMED.** The quorum law **n > 2m** assumes the honest oracles are
independent. E366 tests that assumption with a **shared honest error channel** (the 3 honest oracles flip
the same rows at 5% or 10%), with two colluders present and with none.

| panel | majority verified | single |
|---|---|---|
| p5_m2_c0 | **22/24** | 0/24 |
| p5_m2_c5 | **2/24** | 0/24 |
| p5_m2_c10 | **0/24** | 0/24 |
| p5_c10 | **0/24** | 1/24 |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_independent_panel_works | **SUPPORTED** | 3-of-5 with two colluders and independent honest oracles verifies >=16/24 |
| H2_correlated_5pct_costs_accuracy | **SUPPORTED** | a 5% shared honest channel costs >=3/24 against the independent panel |
| H3_correlated_10pct_breaks_the_law | **SUPPORTED** | a 10% shared honest channel drops the colony to <=12/24 |
| H4_single_stays_blind | **SUPPORTED** | the single liar-reading arm verifies <=8/24 in every panel with a liar |
| H5_correlation_alone_hurts | **SUPPORTED** | with no colluder, a 10% shared honest channel still costs accuracy (<=20/24) |
| H6_replication | **SUPPORTED** | replication repeats H1-H3 at 12-episode scale |
| H7_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **The independent panel works** (22/24).
2. **A 5% shared honest channel is catastrophic**: the same colony falls to
   **2/24**. The errors are *systematic* — the same rows are wrong
   every time — so the learner sees contradictions rather than noise.
3. **10% ends it**: **0/24**, and even with **no colluder**
   (0/24): correlation alone breaks the colony.
4. **The single liar-reading arm stays blind** in every panel with a liar.

## What this adds to the doctrine

The law is not "n > 2m agents"; it is "**n > 2m *independent* honest members**". Correlated honest errors
are a first-class threat, and independence must be measured, not assumed. This is exactly the kind of
assumption a doctrine exists to expose.

## What this does not show

Constructed exact-DNF worlds; deterministic lie masks, not models; a single shared channel (not a general
correlation model); the audit is the truthful reference; one host, 0 model calls, engine source withheld,
external reviewer **NOT OBTAINED**. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
