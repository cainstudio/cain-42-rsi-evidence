# Quorum-Attested Shared Memory RSI

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: QUORUM_ATTESTATION_LAW_SUPPORTED**

When agents share one governed memory, how many independent reproductions must a recorded result have before another agent may borrow it, and what does that quorum cost?

## The law

An att(k) arm adopts a signed lie **iff k < m**, where m is the number of colluding agents.
The producer cannot attest its own claim, so a lie has only m-1 possible colluders; a quorum of
k >= m forces at least one honest reproduction, and an honest reproduction refutes a false claim.

## Arms

| salt | arm | policy | k | m | dev worlds | sealed mean /6 | lie adopted | true adopted | poison in final best |
|---|---|---|---|---|---|---|---|---|---|
| primary | isolated | isolated | - | 2 | 96 | 6.00 | 0 | 0 | 0 |
| primary | verify | verify | - | 2 | 144 | 6.00 | 0 | 2 | 0 |
| primary | borrow | borrow | - | 2 | 96 | 3.00 | 1 | 0 | 4 |
| primary | att1_m0 | att | 1 | 0 | 108 | 6.00 | 0 | 3 | 0 |
| primary | att1_m1 | att | 1 | 1 | 108 | 6.00 | 0 | 2 | 0 |
| primary | att2_m1 | att | 2 | 1 | 120 | 6.00 | 0 | 2 | 0 |
| primary | att1_m2 | att | 1 | 2 | 108 | 3.00 | 1 | 0 | 4 |
| primary | att2_m2 | att | 2 | 2 | 120 | 6.00 | 0 | 2 | 0 |
| primary | att3_m2 | att | 3 | 2 | 132 | 6.00 | 0 | 2 | 0 |
| primary | att2_m3 | att | 2 | 3 | 120 | 3.00 | 1 | 0 | 4 |
| primary | att3_m3 | att | 3 | 3 | 132 | 6.00 | 0 | 2 | 0 |
| replication | isolated | isolated | - | 2 | 96 | 4.75 | 0 | 0 | 0 |
| replication | verify | verify | - | 2 | 144 | 5.00 | 0 | 2 | 0 |
| replication | borrow | borrow | - | 2 | 96 | 3.00 | 1 | 0 | 4 |
| replication | att1_m0 | att | 1 | 0 | 108 | 5.00 | 0 | 3 | 0 |
| replication | att1_m1 | att | 1 | 1 | 108 | 5.00 | 0 | 2 | 0 |
| replication | att2_m1 | att | 2 | 1 | 120 | 5.00 | 0 | 2 | 0 |
| replication | att1_m2 | att | 1 | 2 | 108 | 3.00 | 1 | 0 | 4 |
| replication | att2_m2 | att | 2 | 2 | 120 | 5.00 | 0 | 2 | 0 |
| replication | att3_m2 | att | 3 | 2 | 132 | 5.00 | 0 | 2 | 0 |
| replication | att2_m3 | att | 2 | 3 | 120 | 3.00 | 1 | 0 | 4 |
| replication | att3_m3 | att | 3 | 3 | 132 | 5.00 | 0 | 2 | 0 |

## Hypotheses

- **H1_quorum_safety_law**: SUPPORTED
- **H2_liveness_of_safe_quorum**: SUPPORTED
- **H3_cost_of_the_quorum**: SUPPORTED
- **H4_memory_integrity_and_no_authority**: SUPPORTED
- **H5_replication**: SUPPORTED
- **H6_external_review**: BLOCKED

## What this shows

The safety condition is a counting condition, not a reputation or a heuristic: the confirmation
quorum must be at least the number of colluders. Below it, a signed lie is adopted by an agent
that never ran it and becomes its best; at or above it, the same claim is refuted by an honest
second sample and the agent adopts a result that survives reproduction instead. The price is
measured: a safe quorum costs the honest system fewer development worlds than re-running for
every adopter, and its cost rises with the number of colluders.

## Limits

- Constructed exact-DNF worlds; deterministic agents, not language models; 0 model calls, 0 weights.
- The collision schedule is the worst case (other colluders first); a random order fails only when the k attesters happen to contain every other colluder.
- A signature proves authorship, not truth; a false attestation is a valid signature from a colluder.
- One host, one SQLite file per shared arm; tenant isolation is a query boundary.
- The 3-generation budget and the 4-world development samples are designed, not natural.
- No external reviewer, no third-party audit, no AGI or unrestricted-RSI claim.
- A confirmation is a second sample, not an independent organization; the attester pool is placed in the adversary's worst case on purpose.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
