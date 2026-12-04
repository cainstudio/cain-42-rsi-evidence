# ACT-1 limitations

- **Real traffic, not customer data.** The rows are this host's Traefik access log. No tenant or customer workload
  is involved, and `ip_hash` is never selected.
- **One split.** Train and verify are disjoint samples of 2026-11-28; sealed is 2026-11-29. One day is not a season.
- **Imbalanced label.** `status >= 400` is ~6% of rows; accuracy is dominated by the majority class, so F1,
  precision and recall are reported instead.
- **Weak signal, refused.** The capability did not clear its F1 floor and was **not applied**. The sealed number is
  disclosed only as "would score if forced".
- **Frozen operator.** The search is GENESIS-2's; ACT-1 adds no new search mechanism.
- **Boundary is in-process.** MCPGate runs in-process on loopback, not as a separate host or cluster.
- **No external reviewer, no third-party audit, 0 independent reproductions.**
