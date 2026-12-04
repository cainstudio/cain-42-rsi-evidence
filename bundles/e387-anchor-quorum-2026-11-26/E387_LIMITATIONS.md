# E387 — limitations

- Constructed stores and witnesses on one host; signatures are modelled, not fetched over the network.
- The witnesses are assumed independent; a quorum of one operator is a single anchor with extra steps.
- The reader knows the membership and checks distinct witness keys.
- Colluders are counted, not modelled as an optimal adversary; honest witnesses never disagree.
- Every value is exact; the boundary is a counting predicate.
- The cost is signature checks per read; network latency and money are unpriced.
- One host; 0 model calls; $0 API; 0 weights trained.
- Engine source withheld; public verification is record-level and rebuilds the stores, chains and boundaries.
- External reviewer NOT OBTAINED; no third-party audit; not general intelligence.
- AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.
