# E382 — final report

**EQUIVOCATION_NEEDS_ANCHOR** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Generated 2026-11-26T18:24:30Z at `cba783ecce036a388f43b2ea03fe3be70386261f`. 24 sealed stores (2 fresh salts x 12 store seeds), 8 agents, 32 records, 8 development stores.

## The law

A local hash chain and signature verification detect tampering by an outside party, not a store that serves a self-consistent fork or a valid prefix. Cross-agent head gossip detects a split view only; a consistent lie to every agent is invisible without a reference outside the store. The shared memory therefore needs an independent anchor (or a quorum) for equivocation resistance.

## Result

| scenario | LOCAL | HEAD_GOSSIP | FULL_GOSSIP | ANCHOR |
|---|---|---|---|---|
| HONEST | 0% | 0% | 0% | 0% |
| FORK_ONE | 0% | 100% | 100% | 100% |
| REWIND_ONE | 0% | 100% | 100% | 100% |
| FORK_ALL | 0% | 0% | 0% | 100% |
| REWIND_ALL | 0% | 0% | 0% | 100% |

Costs (modelled bytes per store): LOCAL 0, HEAD_GOSSIP 1120, FULL_GOSSIP 114688, ANCHOR 320.

## Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_local_is_blind | SUPPORTED | local chain and signature verification detects none of the four attacks (a self-consistent fork and a valid prefix both pass) in 12/12 instances |
| H2_gossip_detects_split_only | SUPPORTED | head gossip detects the two split views in 12/12 and misses the two consistent lies in 12/12 |
| H3_anchor_detects_all | SUPPORTED | the independent anchor detects all four attacks in 12/12 instances |
| H4_full_gossip_is_not_better | SUPPORTED | full-chain gossip has the same detection as head gossip in 12/12 and costs at least 10x more in 12/12 |
| H5_honest_no_false_positive | SUPPORTED | every mechanism has 0 false positives on the honest store in 12/12 instances |
| H8_dev_selection | SUPPORTED | development-only selection chose ANCHOR; on the sealed set it detects all four attacks in 12/12 instances |
| H6_replication | SUPPORTED | the replication salt repeats H1-H5 and H8: H1_local_is_blind=SUPPORTED; H2_gossip_detects_split_only=SUPPORTED; H3_anchor_detects_all=SUPPORTED; H4_full_gossip_is_not_better=SUPPORTED; H5_honest_no_false_positive=SUPPORTED; H8_dev_selection=SUPPORTED |
| H7_external_review | BLOCKED | no external reviewer; no third-party audit |

## Development-only selection

Selected: **ANCHOR** — min cost among mechanisms detecting all four attacks on the dev stores.

| mechanism | detected | cost |
|---|---|---|
| LOCAL | 0/32 | 0 |
| HEAD_GOSSIP | 16/32 | 1120 |
| FULL_GOSSIP | 16/32 | 114688 |
| ANCHOR | 32/32 | 320 |

## Replication

Replication verdict: **SUPPORTED**.
- H1_local_is_blind: **SUPPORTED** — local chain and signature verification detects none of the four attacks (a self-consistent fork and a valid prefix both pass) in 12/12 instances
- H2_gossip_detects_split_only: **SUPPORTED** — head gossip detects the two split views in 12/12 and misses the two consistent lies in 12/12
- H3_anchor_detects_all: **SUPPORTED** — the independent anchor detects all four attacks in 12/12 instances
- H4_full_gossip_is_not_better: **SUPPORTED** — full-chain gossip has the same detection as head gossip in 12/12 and costs at least 10x more in 12/12
- H5_honest_no_false_positive: **SUPPORTED** — every mechanism has 0 false positives on the honest store in 12/12 instances
- H8_dev_selection: **SUPPORTED** — development-only selection chose ANCHOR; on the sealed set it detects all four attacks in 12/12 instances

## Per-instance

| instance | anchor | fork | rewind | fork valid | rewind valid |
|---|---|---|---|---|---|
| primary/store-82088 | 407cc9a510a5… | bf81d1ed16d8… | d1b576b86f19… | True | True |
| primary/store-83088 | 89b64d1ee20a… | d0d459ab318f… | dbc59858cefd… | True | True |
| primary/store-84088 | bf311686f9cb… | 46dedb99eb86… | c5092cb8b59e… | True | True |
| primary/store-85088 | 20b4a629f163… | 301dc2f9201d… | 54f51f2d203b… | True | True |
| primary/store-86088 | 2261897b4b14… | b927531f6e41… | a1db62f3eb61… | True | True |
| primary/store-87088 | abdbf2c1e50c… | 4c52bc27cd8a… | c57d2fc1fc13… | True | True |
| primary/store-88088 | a3e5b193a6c1… | 41359106a5e3… | 4a7aac519f44… | True | True |
| primary/store-89088 | 659773ff7b2f… | 85aa59e5ae65… | 80817495d082… | True | True |
| primary/store-90088 | 640d558738ae… | ad516cae59d7… | 6f7bbc4d615f… | True | True |
| primary/store-91088 | 3c0152867b8b… | 85e534823ae7… | 6d89235cff28… | True | True |
| primary/store-92088 | 7be22fe77ec2… | 950ca41593d8… | 672b316900a6… | True | True |
| primary/store-93088 | d9cdaf27c059… | 93c4bd077a2c… | 91fd916960c8… | True | True |
| replication/store-82016 | 00cc0fda17b9… | 46ee02f07f87… | ac6a37200e23… | True | True |
| replication/store-83016 | 91d098316e8c… | 2283fb24a8a4… | 75dd4bb1e9cc… | True | True |
| replication/store-84016 | d24ab1d1dfeb… | d4eec2a72aad… | 9847e30bcb89… | True | True |
| replication/store-85016 | 0aec19434e31… | 3779b5ed3c0c… | bb5d83535aaa… | True | True |
| replication/store-86016 | 1e8db4f197c9… | 5266250d1c7d… | 018c3b329f3e… | True | True |
| replication/store-87016 | 641f0c9d91ee… | ee10f94b0bd8… | c512b23c6c83… | True | True |
| replication/store-88016 | 0e139199a310… | 4e8ac8231f86… | b8d9f0c10805… | True | True |
| replication/store-89016 | c21356649449… | cb549f7a0eba… | 4c460f2e7e1d… | True | True |
| replication/store-90016 | 3c6050001fce… | 4fd244bd4a31… | 415c4610c91b… | True | True |
| replication/store-91016 | a3b52b949e18… | dbf4cb16e770… | d9f5ace7ea38… | True | True |
| replication/store-92016 | a3830d3e7c66… | 8fb87c437323… | e0b9ee71622f… | True | True |
| replication/store-93016 | 1195d02b359b… | 669b7406e4ef… | 1433fdd36a38… | True | True |

## Limits

- a single-host, in-process store; the equivocation is modelled by the heads the store serves to each agent
- the colluding writer's signatures are valid by construction; the study is about equivocation, not forgery
- the anchor is an independent honest head; a real deployment needs the PBFT/QaaS anchor (E357-A/E362-B) or an equivalent external log
- message costs are modelled (fixed head and record sizes), not measured network bytes
- every value is exact: the chains are built deterministically and the detection predicates are closed-form
- one host; 0 model calls; $0 API; 0 weights trained
- engine source withheld from the public bundle; the standalone verifier recomputes every chain, head, detection and verdict
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
