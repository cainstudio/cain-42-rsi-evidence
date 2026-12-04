# E368 — Final report: Correlated Audit Error

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: CORRELATED_AUDIT_LIVENESS_SUPPORTED.** E363 showed a colluding audit denies rather than forges. E368
tests the same question with **correlated honest error**: two of the three audit oracles share a
systematic error channel (the same rows are wrong for both) at 5% and 10%.

| colony | truth | corr5 | corr10 | single |
|---|---|---|---|---|
| p5_honest | **20/24** (fa 0) | **10/24** (fa 0) | **2/24** (fa 0) | **0/24** (fa 0) |
| p5_m2 | **21/24** (fa 1) | **5/24** (fa 0) | **2/24** (fa 1) | **0/24** (fa 0) |

*(accepted_correct / 24; fa = false accepts)*

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_truthful_audit_works | **SUPPORTED** | truthful audit accepts the working colony >=20/24 with <=1 false accept |
| H2_correlated_5pct_denies | **SUPPORTED** | a 5% shared honest error channel in the audit drops accepted-correct to <=10/24 |
| H3_correlated_10pct_collapses | **SUPPORTED** | a 10% shared honest error channel drops accepted-correct to <=5/24 |
| H4_failure_is_denial_not_forgery | **SUPPORTED** | correlated audit error produces <=2 false accepts in both correlated audits |
| H5_single_liar_audit_fails | **SUPPORTED** | a one-liar audit accepts <=8/24 |
| H6_replication | **SUPPORTED** | replication repeats H1-H3 at 12-episode scale |
| H7_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **The truthful audit works** (21/24, 1 FA).
2. **A 5% shared honest channel in the audit collapses liveness**:
   5/24, and 10% 2/24.
3. **The failure is denial, not forgery** (0 and
   1 false accepts): the correlated audit rejects true claims.
4. **The single-liar audit fails** (0/24).

## What this adds to the doctrine

Independence is required at **every layer**: data (E366), audit (E368) and anchor (E367). A correlated
audit does not need a colluder to break the guarantee; ordinary shared error is enough, and the failure
mode is denial.

## What this does not show

Constructed exact-DNF worlds; deterministic lie masks, not models; one shared channel; the audit majority
is the reference; one host, 0 model calls, engine source withheld, external reviewer **NOT OBTAINED**. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
