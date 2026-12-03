# E438-C — Cross-host replication of the signed memory

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `CROSS_HOST_REPLICATION_SUPPORTED`.**

The 16-entry signed memory replicated to **45.76.169.191** byte-identically (remote SHA-256 equals local on both salts). Deleting the remote failed a file check; a re-push restored identity. A **remote tail truncation** to 12 lines passed a per-line check but the **locally pinned head detected** it (root mismatch). The local library still solves **24/24** on the sealed endpoint.

**The finding: the remote is a replica, not an authority.** Identity is a byte comparison; loss fails closed; truncation needs a head held outside the replica.

## Limits
Constructed value-algebra microcosm; deterministic arithmetic, not LLM agents; the remote is written by an SSH push after the local commit, not a remote-first append; two hosts in one administrative domain; 0 model calls; external reviewer NOT OBTAINED; not general RSI.
