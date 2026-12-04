# E382 — limitations

- A single-host, in-process store; equivocation is modelled by the heads the store serves to each agent.
- The colluding writer's signatures are valid by construction: the study is about equivocation, not forgery.
- The anchor is an independent honest head; a real deployment needs the PBFT/QaaS anchor (E357-A/E362-B)
  or an equivalent external append-only log.
- Message costs are modelled from fixed head/record sizes, not measured network bytes.
- Every value is exact: the chains are built deterministically and the detection predicates are
  closed-form.
- One host; 0 model calls; $0 API; 0 weights trained.
- The engine source is withheld under the IP rule; public verification is record-level and rebuilds the
  stores, chains, heads and detections, not a network simulation.
- External reviewer NOT OBTAINED; no third-party audit; not general intelligence.
- AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.
