# E389 — final report

**CORRELATED_FAILURE_LIMIT_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Generated 2026-11-26T19:57:39Z at `90c26fd25dca4eb673b782b6d40ba397438ac549`. 24 sealed stores (2 fresh salts x 12 store seeds), 8 development stores.

## The law

With correlated failures, availability is (1-rho) times the independent availability: a common-mode event takes every honest witness at once. Safety (Q-1 colluders) is unchanged, but the liveness margin (n-f-Q) is only usable under independence; at rho=1 no policy is available and the majority's advantage over 2f+1 is zero.

## Result (p=5%, f=2)

| policy | n | Q | margin | A(0) | A(.25) | A(.5) | A(.75) | A(1) |
|---|---|---|---|---|---|---|---|---|
| MAJ4 | 4 | 3 | -1 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| MAJ7 | 7 | 4 | 1 | 97.7% | 73.3% | 48.9% | 24.4% | 0.0% |
| BFT7 | 7 | 5 | 0 | 77.4% | 58.0% | 38.7% | 19.3% | 0.0% |
| MAJ10 | 10 | 6 | 2 | 99.4% | 74.6% | 49.7% | 24.9% | 0.0% |
| BFT10 | 10 | 7 | 1 | 94.3% | 70.7% | 47.1% | 23.6% | 0.0% |
| ALL10 | 10 | 10 | -2 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |

## Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_independent_limit_reproduced | SUPPORTED | at rho=0 the availability equals E388's independent value for every policy and p in 12/12 instances |
| H2_correlation_formula | SUPPORTED | availability is exactly (1-rho)*independent + rho*common_mode in 360/360 cases |
| H3_majority_gap_shrinks | SUPPORTED | the MAJ7-minus-BFT7 availability gap never grows with rho and is 0 at rho=1 in 12/12 instances |
| H4_common_mode_kills_all | SUPPORTED | at rho=1 every policy has 0 availability in 12/12 instances |
| H5_safety_unchanged_liveness_collapses | SUPPORTED | Q-1 safety is unchanged by correlation while availability at rho=0.5 is never above the independent value in 12/12 instances |
| H8_dev_selection | SUPPORTED | development-only selection chose MAJ10; on the sealed set it has the highest rho=0.5, p=5% availability among policies with a non-negative margin in 12/12 instances |
| H6_replication | SUPPORTED | the replication salt repeats H1-H5 and H8: H1_independent_limit_reproduced=SUPPORTED; H2_correlation_formula=SUPPORTED; H3_majority_gap_shrinks=SUPPORTED; H4_common_mode_kills_all=SUPPORTED; H5_safety_unchanged_liveness_collapses=SUPPORTED; H8_dev_selection=SUPPORTED |
| H7_external_review | BLOCKED | no external reviewer; no third-party audit |

## Development-only selection

Selected: **MAJ10** — max availability at rho=0.5, p=5%, f=2 among policies with a non-negative margin.

| policy | margin | availability | cost |
|---|---|---|---|
| MAJ4 | -1 | 0.0% | 3 |
| MAJ7 | 1 | 48.9% | 4 |
| BFT7 | 0 | 38.7% | 5 |
| MAJ10 | 2 | 49.7% | 6 |
| BFT10 | 1 | 47.1% | 7 |
| ALL10 | -2 | 0.0% | 10 |

## Replication

Replication verdict: **SUPPORTED**.
- H1_independent_limit_reproduced: **SUPPORTED** — at rho=0 the availability equals E388's independent value for every policy and p in 12/12 instances
- H2_correlation_formula: **SUPPORTED** — availability is exactly (1-rho)*independent + rho*common_mode in 360/360 cases
- H3_majority_gap_shrinks: **SUPPORTED** — the MAJ7-minus-BFT7 availability gap never grows with rho and is 0 at rho=1 in 12/12 instances
- H4_common_mode_kills_all: **SUPPORTED** — at rho=1 every policy has 0 availability in 12/12 instances
- H5_safety_unchanged_liveness_collapses: **SUPPORTED** — Q-1 safety is unchanged by correlation while availability at rho=0.5 is never above the independent value in 12/12 instances
- H8_dev_selection: **SUPPORTED** — development-only selection chose MAJ10; on the sealed set it has the highest rho=0.5, p=5% availability among policies with a non-negative margin in 12/12 instances

## D1 — preregistration arithmetic (pre-publication)

The H2 denominator was stated as **720** (24 stores) in the prereregistration; the primary gate evaluates 12 stores, so the exact count is **360** (12 stores × 6 policies × 5 rho values). The predicate and every measurement are unchanged.

## Limits

- constructed stores and witnesses on one host; signatures modelled
- one common-mode mechanism; two failure modes (common or independent) only
- witnesses are assumed independent within the non-common case
- the reader knows the membership and requires Q distinct signatures
- every value is exact; availability is the closed-form mixture, not a simulation
- the cost is signature checks; network latency and money are unpriced
- one host; 0 model calls; $0 API; 0 weights trained
- engine source withheld; the standalone verifier recomputes every availability and boundary
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
