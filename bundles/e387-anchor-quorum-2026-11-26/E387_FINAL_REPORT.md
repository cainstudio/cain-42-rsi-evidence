# E387 — final report

**ANCHOR_QUORUM_LAW_SUPPORTED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Generated 2026-11-26T19:02:44Z at `2d1bf6523b56a952fd5b4982db26a3c00ceb0d8e`. 24 sealed stores (2 fresh salts x 12 store seeds), 32 records, 8 development stores.

## The law

A single anchor is one point of trust: one colluder fools it. A witness quorum is fooled only when the colluders reach Q, so it tolerates Q-1 colluders, at a cost of Q signature checks per read. Independence is the assumption: a quorum of representatives of the same operator is one colluder, not Q witnesses.

## Result

| policy | n | Q | tolerates | cost | fooled at c=1 | fooled at c=Q |
|---|---|---|---|---|---|---|
| SINGLE | 1 | 1 | 0 | 1 | 100% | 100% |
| MAJ4 | 4 | 3 | 2 | 3 | 0% | 100% |
| ALL4 | 4 | 4 | 3 | 4 | 0% | 100% |
| MAJ7 | 7 | 4 | 3 | 4 | 0% | 100% |
| BFT7 | 7 | 5 | 4 | 5 | 0% | 100% |
| ALL7 | 7 | 7 | 6 | 7 | 0% | 100% |
| MAJ10 | 10 | 6 | 5 | 6 | 0% | 100% |
| BFT10 | 10 | 7 | 6 | 7 | 0% | 100% |
| ALL10 | 10 | 10 | 9 | 10 | 0% | 100% |

## Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_single_anchor_is_one_colluder | SUPPORTED | a single anchor is fooled by one colluding operator in 12/12 instances |
| H2_quorum_boundary | SUPPORTED | the reader is fooled exactly when the colluders reach Q, for every policy and feasible count, in 828/828 cases |
| H3_majority_tolerates_q_minus_one | SUPPORTED | each majority quorum tolerates Q-1 colluders (MAJ4 2, MAJ7 3, MAJ10 5) in 12/12 instances |
| H4_cost_is_the_quorum | SUPPORTED | the read cost is Q signature checks in 12/12 instances (single 1, all n) |
| H5_honest_no_false_positive | SUPPORTED | with no colluders no policy rejects the honest head in 12/12 instances |
| H8_dev_selection | SUPPORTED | development-only selection chose MAJ4; on the sealed set it tolerates 2 colluders at the fewest signature checks in 12/12 instances |
| H6_replication | SUPPORTED | the replication salt repeats H1-H5 and H8: H1_single_anchor_is_one_colluder=SUPPORTED; H2_quorum_boundary=SUPPORTED; H3_majority_tolerates_q_minus_one=SUPPORTED; H4_cost_is_the_quorum=SUPPORTED; H5_honest_no_false_positive=SUPPORTED; H8_dev_selection=SUPPORTED |
| H7_external_review | BLOCKED | no external reviewer; no third-party audit |

## Development-only selection

Selected: **MAJ4** — the fewest signature checks (3) that tolerate 2 colluders.

| policy | n | Q | cost | tolerated |
|---|---|---|---|---|
| SINGLE | 1 | 1 | 1 | 0 |
| MAJ4 | 4 | 3 | 3 | 2 |
| ALL4 | 4 | 4 | 4 | 3 |
| MAJ7 | 7 | 4 | 4 | 3 |
| BFT7 | 7 | 5 | 5 | 4 |
| ALL7 | 7 | 7 | 7 | 6 |
| MAJ10 | 10 | 6 | 6 | 5 |
| BFT10 | 10 | 7 | 7 | 6 |
| ALL10 | 10 | 10 | 10 | 9 |

## Replication

Replication verdict: **SUPPORTED**.
- H1_single_anchor_is_one_colluder: **SUPPORTED** — a single anchor is fooled by one colluding operator in 12/12 instances
- H2_quorum_boundary: **SUPPORTED** — the reader is fooled exactly when the colluders reach Q, for every policy and feasible count, in 828/828 cases
- H3_majority_tolerates_q_minus_one: **SUPPORTED** — each majority quorum tolerates Q-1 colluders (MAJ4 2, MAJ7 3, MAJ10 5) in 12/12 instances
- H4_cost_is_the_quorum: **SUPPORTED** — the read cost is Q signature checks in 12/12 instances (single 1, all n)
- H5_honest_no_false_positive: **SUPPORTED** — with no colluders no policy rejects the honest head in 12/12 instances
- H8_dev_selection: **SUPPORTED** — development-only selection chose MAJ4; on the sealed set it tolerates 2 colluders at the fewest signature checks in 12/12 instances

## D1 — preregistration arithmetic (pre-publication)

The H2 denominator was misstated as **662** in the prereregistration; the exact count is **828** (12 stores x 69 feasible (policy, c) cases). The predicate (fooled iff c >= Q) and every measurement are unchanged; the run and the verifier use the computed 828.

## Limits

- constructed stores and witnesses on one host; signatures are modelled, not fetched over the network
- the witnesses are assumed independent; a quorum of one operator is a single anchor with extra steps
- the reader is assumed to know the membership and to check distinct witness keys
- colluders are counted, not modelled as an optimal adversary; honest witnesses never disagree
- every value is exact; the boundary is a counting predicate
- the cost is signature checks per read; network latency and money are unpriced
- one host; 0 model calls; $0 API; 0 weights trained
- engine source withheld; the standalone verifier rebuilds every chain and recomputes every boundary
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
