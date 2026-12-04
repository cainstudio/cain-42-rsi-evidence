# LSE Limitations

- Constructed selection microcosm: a run is a 40-trial Bernoulli sample, not a model call; the study measures lease and healing, not the research procedures.
- The lease is modelled in rounds; the drill uses a real per-node lease table, not a wall-clock distributed lease.
- The partition is a fixed split of nodes and roots, not a network; the minority side's honest work is not modelled.
- STALE_LEASE is a bug model: a minority that ignores expiry looks available and double-admits.
- HEAL_DEDUPE models a global dedupe at heal; it discards the duplicate run assignments, not the underlying runs.
- Forty worlds per salt, two salts, one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

- The lease is modelled in rounds and exercised as a per-node table, not a wall-clock distributed lease protocol.
- The partition is a fixed node/root split; a healing network and a real Raft/PBFT log are not implemented.
- The stale side's work is discarded at heal; its honest work is not modelled.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
