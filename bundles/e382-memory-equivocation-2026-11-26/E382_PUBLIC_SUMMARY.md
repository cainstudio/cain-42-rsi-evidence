# E382 — Memory equivocation

**Verdict: EQUIVOCATION_NEEDS_ANCHOR** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

The owner directive makes one governed shared memory a pillar. E382 asks what a **store that equivocates**
can get away with: a self-consistent fork (a different record at the same position, chain re-hashed,
colluding writer's signatures valid) or a valid prefix (a rewind).

| attack | LOCAL | HEAD_GOSSIP | FULL_GOSSIP | ANCHOR |
|---|---|---|---|---|
| FORK_ONE | **0%** | 100% | 100% | 100% |
| REWIND_ONE | **0%** | 100% | 100% | 100% |
| FORK_ALL | **0%** | **0%** | **0%** | **100%** |
| REWIND_ALL | **0%** | **0%** | **0%** | **100%** |
| HONEST | 0 false positives | 0 | 0 | 0 |

**The law.** A local hash chain and signature verification detect tampering by an outside party, not a
store that serves a self-consistent fork or a valid prefix. Head gossip detects a **split view** only; a
consistent lie to every agent is invisible without a reference outside the store. Full-chain gossip has
the same detection as head gossip at **~100×** the cost. The shared memory needs an **independent
anchor** (the PBFT/QaaS anchor or an equivalent external log) for equivocation resistance.

24 sealed instances · 8 development stores · 0 model calls · $0 API · 0 weights. Engine source withheld;
the standalone verifier rebuilds every store and chain and recomputes every detection and the verdict.
