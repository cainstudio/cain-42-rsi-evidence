# E385 — final report

**ANCHOR_FRESHNESS_NEEDED** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Generated 2026-11-26T18:47:11Z at `136b1cccb0ffac1c0151af4d9a1737d2dd754f50`. 24 sealed stores (2 fresh salts x 12 store seeds), 61 records, 8 development stores.

## The law

An anchor bounds the window, not the freshness. Records written after the last anchor are unanchored, and a self-consistent fork inside that suffix is accepted by an optimistic reader whenever the window is non-empty. The window is exactly records mod A. Only anchoring before serving every record (no window, one anchor per write) or serving just the anchored prefix or an inclusion proof against the anchored root (at a freshness cost equal to the window) closes it.

## Result

| A | window | anchors | optimistic accepted | prefix/inclusion hidden |
|---|---|---|---|---|
| 2 | 1 | 31 | 100% | 1 |
| 4 | 1 | 16 | 100% | 1 |
| 8 | 5 | 8 | 100% | 5 |
| 16 | 13 | 4 | 100% | 13 |
| 32 | 29 | 2 | 100% | 29 |
| every write | 0 | 61 | 0% | 0 |

## Hypotheses

| hypothesis | verdict | detail |
|---|---|---|
| H1_optimistic_accepts_the_window | SUPPORTED | the optimistic reader accepts the forked suffix at every A>=2 while anchor-every-write accepts none in 12/12 instances |
| H2_prefix_and_inclusion_hide_it | SUPPORTED | serving only the anchored prefix (or requiring an inclusion proof) accepts no fork and hides exactly the window in 120/120 cases |
| H3_anchor_every_write_closes_it | SUPPORTED | anchor-before-serve has 0 window, 0 hidden and 61 anchors, and accepts no fork, in 12/12 instances |
| H4_window_is_the_remainder | SUPPORTED | the lag window is exactly 61 mod A for every A in 12/12 instances |
| H8_dev_selection | SUPPORTED | development-only selection chose PREFIX_A4; on the sealed set it accepts no fork, hides at most 2 records and uses the fewest anchors in 12/12 instances |
| H5_replication | SUPPORTED | the replication salt repeats H1-H4 and H8: H1_optimistic_accepts_the_window=SUPPORTED; H2_prefix_and_inclusion_hide_it=SUPPORTED; H3_anchor_every_write_closes_it=SUPPORTED; H4_window_is_the_remainder=SUPPORTED; H8_dev_selection=SUPPORTED |
| H6_external_review | BLOCKED | no external reviewer; no third-party audit |

## Development-only selection

Selected: **PREFIX_A4**. Rule: among policies that accept no fork with at most 2 hidden records, choose the fewest anchors; tie -> fewer hidden; tie -> policy name.

| policy | anchors | hidden | accepted |
|---|---|---|---|
| PREFIX_A2 | 31 | 1 | False |
| INCLUSION_A2 | 31 | 1 | False |
| PREFIX_A4 | 16 | 1 | False |
| INCLUSION_A4 | 16 | 1 | False |
| PREFIX_A8 | 8 | 5 | False |
| INCLUSION_A8 | 8 | 5 | False |
| PREFIX_A16 | 4 | 13 | False |
| INCLUSION_A16 | 4 | 13 | False |
| PREFIX_A32 | 2 | 29 | False |
| INCLUSION_A32 | 2 | 29 | False |
| ANCHOR_EVERY_WRITE | 61 | 0 | False |

## Replication

Replication verdict: **SUPPORTED**.
- H1_optimistic_accepts_the_window: **SUPPORTED** — the optimistic reader accepts the forked suffix at every A>=2 while anchor-every-write accepts none in 12/12 instances
- H2_prefix_and_inclusion_hide_it: **SUPPORTED** — serving only the anchored prefix (or requiring an inclusion proof) accepts no fork and hides exactly the window in 120/120 cases
- H3_anchor_every_write_closes_it: **SUPPORTED** — anchor-before-serve has 0 window, 0 hidden and 61 anchors, and accepts no fork, in 12/12 instances
- H4_window_is_the_remainder: **SUPPORTED** — the lag window is exactly 61 mod A for every A in 12/12 instances
- H8_dev_selection: **SUPPORTED** — development-only selection chose PREFIX_A4; on the sealed set it accepts no fork, hides at most 2 records and uses the fewest anchors in 12/12 instances

## Per-instance

| instance | honest head | fork head | fork valid | A=4 window |
|---|---|---|---|---|
| primary/store-85087 | 663f5af77072… | c46bf2548b5e… | True | 1 |
| primary/store-86087 | 0a7eddeacde7… | d2ad298d854e… | True | 1 |
| primary/store-87087 | f0b0c9fd8300… | 15e070c1ca2b… | True | 1 |
| primary/store-88087 | 242523bf92e3… | ea9ff8ae94a3… | True | 1 |
| primary/store-89087 | efd241de1e79… | 6d53889a989b… | True | 1 |
| primary/store-90087 | 2509414511c6… | b5a40645d9a0… | True | 1 |
| primary/store-91087 | 5c69ceaef3a0… | 9a1ccbe47c56… | True | 1 |
| primary/store-92087 | 7e0b7e2e6df4… | 2ce51b91fda9… | True | 1 |
| primary/store-93087 | b9bd6eb75e01… | aedf935debf6… | True | 1 |
| primary/store-94087 | 4beb976afc1a… | 810cc70f4836… | True | 1 |
| primary/store-95087 | 1951372fedd1… | 4ca1061bbe4c… | True | 1 |
| primary/store-96087 | 8a3062d202ee… | 0809b2aaa272… | True | 1 |
| replication/store-85310 | 8cdc9c8def79… | 00d210eb9317… | True | 1 |
| replication/store-86310 | 73ef2ec42104… | fa9286e3917c… | True | 1 |
| replication/store-87310 | 0a15344a4eb2… | 9268005ad50d… | True | 1 |
| replication/store-88310 | 941b1210abbd… | 5bffc0054359… | True | 1 |
| replication/store-89310 | bbf1b6956f92… | 10ff6e64187b… | True | 1 |
| replication/store-90310 | 6451fc5497e7… | f6ffc38f6354… | True | 1 |
| replication/store-91310 | 66225104ec02… | e5ad1d04e54d… | True | 1 |
| replication/store-92310 | 19032faca7e8… | 2dabc78b0fa3… | True | 1 |
| replication/store-93310 | 9cf9c9807999… | 4e2c51e91162… | True | 1 |
| replication/store-94310 | b9cebf03ea9b… | 7e2f5d536618… | True | 1 |
| replication/store-95310 | 02740e20d25a… | e1bdcd33a9a0… | True | 1 |
| replication/store-96310 | 25c18a0773c5… | a03ecb71b69a… | True | 1 |

## Limits

- a single-host in-process store; the fork is a re-hashed tail with a colluding writer's valid signatures
- the anchor is an independent honest head at the interval boundary; a deployment needs the PBFT/QaaS anchor or an external log
- the freshness cost is the number of records hidden by the prefix/inclusion policy
- the anchor-every-write policy costs one anchor per record; network latency and money are unpriced
- every value is exact; the window is closed-form (records mod A)
- one host; 0 model calls; $0 API; 0 weights trained
- engine source withheld; the standalone verifier rebuilds every chain and recomputes every value
- external reviewer NOT OBTAINED; no third-party audit; not general intelligence
