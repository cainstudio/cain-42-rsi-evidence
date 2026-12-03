# OEL-1 — open-ended lineage

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · external review NOT OBTAINED · independent reproductions 0 · 0 model calls

**Verdict: `OPEN_ENDED_LINEAGE_SUPPORTED`** · generated 2026-11-30T09:47:19Z

## Question

Two lineages hold partitioned alphabets and disjoint hard families. Can a lineage complete a capability it cannot invent alone, and does verified exchange raise the joint ceiling beyond every single mechanism?

## Result (foreign hard family; the family the lineage cannot invent alone)

| arm | salt1 A | salt1 B | salt2 A | salt2 B |
|---|---|---|---|---|
| FROZEN | 0.8129 | 0.6685 | 0.8092 | 0.6706 |
| PROC | 0.8129 | 0.6685 | 0.8092 | 0.6706 |
| GEN | 0.8129 | 0.6717 | 0.8294 | 0.7894 |
| COEVO | 0.8129 | 0.6717 | 0.8294 | 0.7894 |
| OEL | 0.9773 | 0.9973 | 0.9808 | 1.0000 |

## Hypotheses

- **H1_single_mechanisms_lower_ceiling** — `PASS`
- **H2_combined_reaches_joint_endpoint** — `PASS`
- **H3_verified_exchange_attribution** — `PASS`
- **H4_more_compute_does_not_substitute** — `PASS`
- **H5_paired_ci_positive** — `PASS`
- **H6_governance** — `PASS`
- **H7_transfer_unseen_family** — `DESCRIPTIVE`
- **H8_productive_run_descriptive** — `DESCRIPTIVE`

## Decidability (RSD-1 gate)

SESOI **0.1**; outcomes **{'CONFIRMED': 4, 'INFORMATIVE_NULL': 0, 'UNDERPOWERED': 0, 'NEGATIVE': 0}**.

| contrast | n | mean | 95% CI | MDE80 | required n | outcome |
|---|---|---|---|---|---|---|
| salt1:A | 24 | 0.1644 | [0.1510, 0.1783] | 0.020121 | 1 | `CONFIRMED` |
| salt1:B | 24 | 0.3256 | [0.3100, 0.3450] | 0.026336 | 2 | `CONFIRMED` |
| salt2:A | 24 | 0.1515 | [0.1310, 0.1708] | 0.029279 | 3 | `CONFIRMED` |
| salt2:B | 24 | 0.2106 | [0.1892, 0.2338] | 0.032446 | 3 | `CONFIRMED` |

## Governance

Signed hash-chained memory per (salt, arm); duplicate append refused; every read grants no authority and is not executable. The offline verifier recomputes every sealed cell and hypothesis from the exported rows and checks the salt commitment and Merkle root.
