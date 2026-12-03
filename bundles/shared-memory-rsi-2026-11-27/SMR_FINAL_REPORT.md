# Shared Memory RSI — final report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: NOT_SUPPORTED**

Does one governed shared memory make bounded research compound faster than isolation at equal compute, without losing sealed correctness, and does the gain survive a mid-run partition?

## Design

- 4 deterministic research agents, 6 generations, 2 development evaluations per agent per generation.
- Arms: shared governed memory / isolated private memory / shared memory partitioned at generation 3.
- 2 salts (primary, replication); sealed worlds never given to the agents.
- 0 model calls, $0 API, 0 weights; agents are OS processes, not language models.

## Result

### primary
- development AUC: shared **24** vs isolated **24**; curves [4, 4, 4, 4, 4, 4] vs [4, 4, 4, 4, 4, 4]
- generations to best: shared **0** vs isolated **0**
- sealed mean accepted: shared **6.00** vs isolated **6.00**; false accepts shared **0**
- partitioned: final dev **4** (shared 4), sealed **6.00**, rows **40**, chain **True**

### replication
- development AUC: shared **24** vs isolated **24**; curves [4, 4, 4, 4, 4, 4] vs [4, 4, 4, 4, 4, 4]
- generations to best: shared **0** vs isolated **0**
- sealed mean accepted: shared **7.00** vs isolated **7.25**; false accepts shared **0**
- partitioned: final dev **4** (shared 4), sealed **7.25**, rows **40**, chain **True**

## Hypotheses

- **H1_memory_compounds_auc**: NOT_SUPPORTED
- **H2_shared_sealed_non_inferior_zero_false**: NOT_SUPPORTED
- **H3_shared_reaches_best_no_slower_at_equal_compute**: SUPPORTED
- **H4_partition_recovery**: SUPPORTED
- **H5_memory_integrity_and_no_authority**: SUPPORTED
- **H6_replication_H1_H5**: NOT_SUPPORTED
- **H7_external_review**: BLOCKED

## Poison control

The memory accepted a signed claim of **99/5** for a strategy whose governed re-run scored **0/5**. A trusting control scored **2/8** on sealed worlds; the governed agents scored **6/8**. Memory is evidence, not authority.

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

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
