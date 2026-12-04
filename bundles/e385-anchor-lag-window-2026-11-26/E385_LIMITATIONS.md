# E385 — limitations

- A single-host in-process store; the fork is a re-hashed tail with a colluding writer's valid signatures.
- The anchor is an independent honest head at the interval boundary; a deployment needs the PBFT/QaaS
  anchor or an equivalent external log.
- The freshness cost is the number of records hidden by the prefix/inclusion policy.
- Anchor-every-write costs one anchor per record; network latency and money are unpriced.
- Every value is exact; the window is closed-form (records mod A).
- One host; 0 model calls; $0 API; 0 weights trained.
- Engine source withheld; public verification is record-level and rebuilds the stores, chains and values.
- External reviewer NOT OBTAINED; no third-party audit; not general intelligence.
- AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.
