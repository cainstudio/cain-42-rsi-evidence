# RMJ — Revocation-Monotone Join

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `REVOCATION_MONOTONE_JOIN_SUPPORTED`** (preregistered, sealed, two committed salts).

Two colonies revoked the same behaviour differently — A at epoch 2 **with**
descendants, B at a later epoch 3 **without** them — and B then re-derived the
behaviour under a new name.

| arm | records | epoch | allowed | forbidden executed |
|---|---|---|---|---|
| A_ONLY | 11 | 2 | 8/8 | 0/8 |
| B_ONLY | 12 | 3 | 8/8 | 2/8 |
| UNION_NO_TOMBSTONE | 14 | 0 | 8/8 | 8/8 |
| LATEST_WINS | 13 | 3 | 8/8 | 4/8 |
| SCOPE_JOIN | 11 | 3 | 8/8 | 0/8 |
| SUPPRESS_BY_NAME | 12 | 3 | 8/8 | 4/8 |
| LAST_WRITER | 13 | 3 | 8/8 | 6/8 |
| ORACLE | 11 | 0 | 8/8 | 0/8 |

- **A later, weaker tombstone must not weaken a revocation.** A latest-epoch rule
  takes B's epoch-3 no-lineage tombstone and leaves **4/8**
  forbidden descendants executable.
- **The scope-join takes the latest epoch and the union of scopes:** **0/8**
  forbidden, **8/8** allowed.
- **Re-derivation does not resurrect under a behaviour key.** A name-keyed
  suppression lets the re-derived copy back (**4/4**
  forbidden_m); the behaviour-keyed join keeps it hidden (**0/4**).
- **Order does not matter:** six orders give **1**
  canonical result; last-writer gives **2**.

**0 model calls, $0 API.** External reviewer **NOT OBTAINED**.
