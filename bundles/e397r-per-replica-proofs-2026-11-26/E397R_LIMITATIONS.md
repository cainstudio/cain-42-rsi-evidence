# E397-R Limitations

- Four in-process replicas and four real in-process PBFT engines; not a multi-host deployment.
- The proof shows an entry belongs to the committed Merkle root; it does not prove the entry is true.
- The root is notarized once for the four entries; a changing replica needs a fresh root.
- A missing entry removes its own proof; availability of other entries is unaffected.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
