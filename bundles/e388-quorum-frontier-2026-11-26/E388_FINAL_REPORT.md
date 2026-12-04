# E388 — final report

**QUORUM_SAFETY_LIVENESS_FRONTIER_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Generated 2026-11-26T19:20:28Z at `8b9f72c8587a8c95574623b7a5b0abaec85771b0`. 24 sealed stores (2 fresh salts x 12 store seeds), 8 development stores.

## The law

The same quorum Q sets both sides of a witness read. Safety is Q-1 colluders tolerated; the zero-colluder liveness margin is n-Q honest failures. They sum to n-1. The 2f+1 quorum of n=3f+1 has zero liveness margin at f, while a majority leaves floor((n-1)/2) at f=0 and still one at f=2 for n=7/10. Raising Q buys one colluder and costs one honest failure.

## Result

| policy | n | Q | safety | margin0 | f=2 margin | f=2 avail p=1% | p=5% | p=10% | cost |
|---|---|---|---|---|---|---|---|---|---|
| SINGLE | 1 | 1 | 0 | 0 | - | 0.0% | 0.0% | 0.0% | 1 |
| MAJ4 | 4 | 3 | 2 | 1 | -1 | 0.0% | 0.0% | 0.0% | 3 |
| ALL4 | 4 | 4 | 3 | 0 | -2 | 0.0% | 0.0% | 0.0% | 4 |
| MAJ7 | 7 | 4 | 3 | 3 | 1 | 99.9% | 97.7% | 91.9% | 4 |
| BFT7 | 7 | 5 | 4 | 2 | 0 | 95.1% | 77.4% | 59.0% | 5 |
| ALL7 | 7 | 7 | 6 | 0 | -2 | 0.0% | 0.0% | 0.0% | 7 |
| MAJ10 | 10 | 6 | 5 | 4 | 2 | 100.0% | 99.4% | 96.2% | 6 |
| BFT10 | 10 | 7 | 6 | 3 | 1 | 99.7% | 94.3% | 81.3% | 7 |
| ALL10 | 10 | 10 | 9 | 0 | -2 | 0.0% | 0.0% | 0.0% | 10 |

## Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_safety_is_q_minus_one | SUPPORTED | the safety threshold is Q-1 colluders for every policy in 12/12 instances |
| H2_liveness_margin | SUPPORTED | with f colluders the honest-failure margin is exactly n-f-Q (0 when negative) in 564/564 cases |
| H3_conservation_law | SUPPORTED | safety + zero-colluder margin = (Q-1)+(n-Q) = n-1 for every policy in 12/12 instances |
| H4_bft_has_no_liveness_margin | SUPPORTED | the 2f+1 quorum at n=4/7/10 has d_max=0 at f=1/2/3 in 12/12 instances |
| H5_majority_is_more_available | SUPPORTED | at f=2 the majority is strictly more available than 2f+1 at p=1/5/10% for n=7 and n=10 in 12/12 instances |
| H8_dev_selection | SUPPORTED | development-only selection chose MAJ7; on the sealed set it keeps safety >=2 and a 1-failure margin at f=2 at the fewest signatures in 12/12 instances |
| H6_replication | SUPPORTED | the replication salt repeats H1-H5 and H8: H1_safety_is_q_minus_one=SUPPORTED; H2_liveness_margin=SUPPORTED; H3_conservation_law=SUPPORTED; H4_bft_has_no_liveness_margin=SUPPORTED; H5_majority_is_more_available=SUPPORTED; H8_dev_selection=SUPPORTED |
| H7_external_review | BLOCKED | no external reviewer; no third-party audit |

## Development-only selection

Selected: **MAJ7** — safety ≥2 and a 1-failure margin at f=2 at the fewest signatures (4).

| policy | n | Q | safety | margin at f=2 | cost |
|---|---|---|---|---|---|
| SINGLE | 1 | 1 | 0 | -1000000000 | 1 |
| MAJ4 | 4 | 3 | 2 | -1 | 3 |
| ALL4 | 4 | 4 | 3 | -2 | 4 |
| MAJ7 | 7 | 4 | 3 | 1 | 4 |
| BFT7 | 7 | 5 | 4 | 0 | 5 |
| ALL7 | 7 | 7 | 6 | -2 | 7 |
| MAJ10 | 10 | 6 | 5 | 2 | 6 |
| BFT10 | 10 | 7 | 6 | 1 | 7 |
| ALL10 | 10 | 10 | 9 | -2 | 10 |

## Replication

Replication verdict: **SUPPORTED**.
- H1_safety_is_q_minus_one: **SUPPORTED** — the safety threshold is Q-1 colluders for every policy in 12/12 instances
- H2_liveness_margin: **SUPPORTED** — with f colluders the honest-failure margin is exactly n-f-Q (0 when negative) in 564/564 cases
- H3_conservation_law: **SUPPORTED** — safety + zero-colluder margin = (Q-1)+(n-Q) = n-1 for every policy in 12/12 instances
- H4_bft_has_no_liveness_margin: **SUPPORTED** — the 2f+1 quorum at n=4/7/10 has d_max=0 at f=1/2/3 in 12/12 instances
- H5_majority_is_more_available: **SUPPORTED** — at f=2 the majority is strictly more available than 2f+1 at p=1/5/10% for n=7 and n=10 in 12/12 instances
- H8_dev_selection: **SUPPORTED** — development-only selection chose MAJ7; on the sealed set it keeps safety >=2 and a 1-failure margin at f=2 at the fewest signatures in 12/12 instances

## Limits

- constructed stores and witnesses on one host; signatures are modelled
- witnesses are assumed independent; a same-operator quorum collapses to one colluder
- failures are independent with probability p; correlated failures are not modelled
- the reader knows the membership and requires Q distinct signatures
- every value is exact; availability is the binomial CDF, not a simulation
- the cost is signature checks; network latency and money are unpriced
- one host; 0 model calls; $0 API; 0 weights trained
- engine source withheld; the standalone verifier recomputes every margin, availability and boundary
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
