# Shared Memory RSI — One governed shared memory for compounding bounded research

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**  
**Verdict: NOT_SUPPORTED**

- Agents: 4 · generations: 6 · arms: shared / isolated / partitioned · salts: primary, replication
- Evaluations: 288 · model calls: 0 · wall: 869.99s

## Hypotheses
- **H1_memory_compounds_auc**: NOT_SUPPORTED
- **H2_shared_sealed_non_inferior_zero_false**: NOT_SUPPORTED
- **H3_shared_reaches_best_no_slower_at_equal_compute**: SUPPORTED
- **H4_partition_recovery**: SUPPORTED
- **H5_memory_integrity_and_no_authority**: SUPPORTED
- **H6_replication_H1_H5**: NOT_SUPPORTED
- **H7_external_review**: BLOCKED

## Shared vs isolated (development curve)

- **primary**: shared AUC 24 vs isolated 24 (curves [4, 4, 4, 4, 4, 4] vs [4, 4, 4, 4, 4, 4]); shared reaches best at gen 0 vs 0.
- **primary sealed**: shared 6.00 vs isolated 6.00; false accepts 0 vs 0; partitioned 6.00 (rows 40, chain True).
- **replication**: shared AUC 24 vs isolated 24 (curves [4, 4, 4, 4, 4, 4] vs [4, 4, 4, 4, 4, 4]); shared reaches best at gen 0 vs 0.
- **replication sealed**: shared 7.00 vs isolated 7.25; false accepts 0 vs 0; partitioned 7.25 (rows 40, chain True).

## Poison control

- A signed claim of **99/5** was planted for a strategy whose governed re-run scored **0/5**.
- Trusting control sealed score: **2/8**; governed best sealed: **6/8**.

## Limits

- Constructed exact-DNF worlds; four deterministic agents; a small designed 72-configuration space.
- Agents are real OS processes but not language models; no model was called and no weights changed.
- Compute is matched in evaluations, not wall-clock: shared reads a SQLite file, isolated reads local files.
- Shared memory is one SQLite database on one host; tenant isolation is a query boundary.
- Signatures establish authorship, not truth; the memory cannot detect a coherent false claim.
- The partition is simulated by refusing reads and writes for one generation, not by a network fault.
- No external reviewer, no third-party audit, no AGI or general-RSI claim.
- H1 is an AUC comparison on a constructed development set, not proof of general recursive self-improvement.
- The four agents are deterministic procedures, not language models; shared memory is the only cross-agent channel.
- The planted claim is signed by an authorized study agent: memory cannot detect a coherent falsehood, which is why the governed agent re-runs the strategy and a separate sealed evaluation decides.
- This report was assembled from the recorded artifacts after a signing-step API error; no measurement was re-run or changed (see SMR_DEVIATIONS.json).

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**
