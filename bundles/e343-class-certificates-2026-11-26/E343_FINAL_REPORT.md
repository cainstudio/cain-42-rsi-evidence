# E343 — Final report: Class-Complete Certificates for Propositional Rule Identification

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: CLASS_CERTIFICATE_GENERALIZES_SUPPORTED.** E337 showed for sequential machines that a certificate must
cover the declared class, not the decoys an experiment happened to sample. E343 asks the same question
where the learner's uniqueness test is already class-based: exact-length DNF rules with two-literal terms.

| quantity | result |
|---|---|
| instances (2 salts x 6 worlds x 3 conditions) | **36** |
| declared class K=2 / K=3 | **6,232** / **219,144** rules |
| class-greedy certificates leaving a wrong rule | **0** |
| deletion certificates leaving a wrong rule | **0** of 36 |
| mean certificate rows: deletion / class-greedy (any row) / trace-restricted | **10.11** / **8.25** / **10.22** |
| any-row saving against deletion | **18.4%** |
| T2 truths: rows under K=2 / K=3 | **5.33** / **11.50** (**+6.17** rows) |
| SAMPLE_ONE: fitted-decoy misses / T3_K3 instances unsound | **0** / **12 of 12** |
| SAMPLE_ONE mean size / mean class rules left | **5.97** / **16.3** (T3_K3) |
| STATE_ONLY instances unsound / mean class rules left | **36 of 36** / **46,847.5** |
| random cost-matched: mean class rules left / fraction | **1,267.4** / **2.03%** |
| model calls / API spend | **0 / $0.00** |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_class_greedy_sound | **SUPPORTED** | every wrong rule in the declared class is excluded |
| H2a_deletion_class_sound | **SUPPORTED** | the E306 deletion certificate is class-complete in all 24 instances |
| H2b_class_greedy_no_larger | **NOT_SUPPORTED** | trace-restricted class greedy is no larger than deletion in >=75% |
| H3_sample_fitted_unsound | **SUPPORTED** | a one-edit-fitted certificate rejects 100% of its decoys and leaves class rules uncovered in >=50% of T3_K3 |
| H4_state_only_unsound | **SUPPORTED** | per-term witnesses leave >=1 wrong rule in every instance |
| H5_random_cost_matched_leftover | **SUPPORTED** | count-matched random rows leave >=0.5% of the class uncovered on average |
| H6_over_declaration_costs | **SUPPORTED** | certifying the same 2-term truth under K=3 costs >=1 more row |
| H7_replication | **SUPPORTED** | H1, H3, H4 and H5 hold on the replication salt |
| H8_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **The certificate must cover the class.** The class-greedy certificate excluded every one of the
   219,144 wrong rules of the larger declared class, and the E306 deletion certificate
   was class-complete too (0 failures in 36). This is the
   propositional analogue of E337's whole-class result.
2. **A sampled certificate is unsound even when its own audit passes.** SAMPLE_ONE excluded
   **100%** of the one-literal decoys it was fitted to (0 misses), yet left
   class rules alive in **12/12** T3_K3 instances
   (16.3 rules on average). Passing the test you wrote is not proof.
3. **Rows that only separate the terms are not a certificate.** STATE_ONLY left a wrong rule in
   **36/36** instances, on average
   **46,848** of them.
4. **Random rows of the same size do not substitute for structure.** A cost-matched random certificate
   left **1,267** rules (**2.03%**).
5. **Over-declaring the class costs rows.** The same two-term truth needs **5.33**
   rows under K=2 and **11.50** under K=3 (**+6.17**).
6. **Class-greedy is smaller when it may choose any row** (18.4% against the
   deletion certificate) but not reliably smaller when restricted to observed rows (H2b failed and is
   published as failed).
7. **Replication** repeats H1, H3, H4 and H5 on the second salt.

## What this does not show

Constructed exact-length DNF worlds; two declared classes, exhaustively enumerated; greedy certificates
verified sound but not proven minimum. The trace-restricted comparison shows that restricting a class
certificate to observed rows can erase its size advantage. T2_K3 certifications are class-level; the
learner happened to accept every paired world, but a larger class can in general make a smaller truth
non-identifiable. Rows are a design cost, not money or latency. One host, 0 model calls, engine source
withheld, external reviewer **NOT OBTAINED**; the standalone verifier recomputes every hypothesis from
the raw rows.

## Evidence

The bundle carries the preregistration and freeze, both revealed salts, all 36 instances
with eight arms, the class sizes, the row chain, the manifest and the standalone verifier. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
