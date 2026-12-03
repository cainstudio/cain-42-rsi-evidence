# LEV-2 limitations

- Constructed permutation world with a planted motif hierarchy. Not a field result and not a benchmark.
- The process space is **declared** (5,400 configurations in `cain/level_e2/engine2.py`), not open code.
  The study measures selection/rewriting inside a fixed space, not invention of a new space.
- Claude proposes numeric configurations from a compact record; it never sees the eval world or the
  sealed tasks. One model family (`claude-opus-5-5`, effort medium); outputs are cached, so a re-run
  does not re-sample.
- H2/H2c test the *proposer instruction* being rewritten, not the underlying model weights.
- 24 lineages, two committed salts, one host; paired sign tests with Holm correction; bootstrap CIs.
- The same team wrote the world, engine, prompts and analysis. No external reviewer, no third-party audit,
  no independent reproduction.
- A negative here does **not** mean recursive self-improvement is impossible; it means this route
  (a model rewriting its own numeric proposer instruction on a saturating constructed task) produced
  no improvement at this budget.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
