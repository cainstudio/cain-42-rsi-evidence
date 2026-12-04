# E378-Q — The Quorum-Side Digest Index

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `QUORUM_DIGEST_INDEX_SUPPORTED`.**

E377-R showed a replayed digest received a new sequence. E378-Q adds a service-side index: before
ordering, the QaaS looks up `(tenant, digest, configuration_hash)` and returns the first receipt and
sequence unchanged. Verified over **four real in-process PBFT engines**.

| case | sequences | result |
|---|---|---|
| same tenant + digest, replayed | **1 / 1** | same sequence; second marked `idempotent_replay`, `digest_index=hit` |
| different digest | 2 | new sequence |
| different tenant, same digest | 3 | new sequence |
| index disabled (control) | 4 / 5 | two sequences (the old behaviour) |

Every receipt verifies offline. The index hit count is **1** over 3 entries.
