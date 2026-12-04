# QRG Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**QUORUM_RUN_REGISTRY_SUPPORTED** (preregistered). Healthy: 4 votes, 0% for every mode. Partition: WEAK/SINGLE 96 votes and 92% / 85% capture; QUORUM3/5 48 votes and 12% / 0%. Minority availability 0% under quorum vs 100% under weak.

## Hypotheses

- **H1_healthy_quorum_closes_rehoming**: SUPPORTED
- **H2_quorum_breaks_the_merged_count**: SUPPORTED
- **H3_availability_is_the_price**: SUPPORTED
- **H4_honest_control**: SUPPORTED
- **H5_integrity_and_drill**: SUPPORTED
- **H6_limit_at_most_one_side_admits**: LIMIT_CONFIRMED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/qrg-quorum-registry-2026-11-28/>
- Auditor: `verify_qrg_offline.py` (re-derives every admitted set, vote, availability, double admission and the verdict)
- Drill: {"fresh_acks": 3, "fresh_admitted": true, "duplicate_acks": 0, "duplicate_admitted": false, "minority_acks": 1, "minority_admitted": false, "quorum": 2, "nodes": 3}
- Generated: 2026-11-28T22:29:43Z

## Limits

- Constructed selection microcosm: a run is a 40-trial Bernoulli sample, not a model call; the study measures quorum admission, not the research procedures.
- The registry nodes are real SQLite files on one host; the drill exercises three nodes, not a WAN cluster.
- A partition is modelled as a fixed split of the registry nodes and the attacker's roots; the network and consensus protocol are not simulated.
- SINGLE models a split copy of the one node; a real single node would simply be down on one side.
- PARTITION availability is reported for a colony on the majority and on the minority side separately.
- Forty worlds per salt, two salts, one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
