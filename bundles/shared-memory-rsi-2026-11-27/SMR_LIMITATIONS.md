# Shared Memory RSI — limitations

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
- The poisoned claim is signed by an authorized agent; the memory cannot detect a coherent falsehood.
- The partition is a refusal of reads and writes for one generation, not a network partition.
- AUC is a constructed-development statistic and does not generalise to professional research.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
