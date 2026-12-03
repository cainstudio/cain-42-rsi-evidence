# E440-N — Denial of experiment

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `PARTIAL`.** A memory that says *already tried, it failed* can delete a trial. An
insider marks the oracle arm of every cell as done with utility −1000 before anyone tries it.

| arm | final policy accuracy | trials |
|---|---|---|
| honest | 100% | 80 |
| trust the done record | 0% | 64 |
| re-run 25% of inherited records | 25% | 67 |
| re-run the decision-critical record | 100% | 80 |
| no memory (3 of 5 arms) | 69% | 48 |

- **The attack is total:** trusting a false "done" record loses the best arm in every cell (0%).
- **Sampling is weak** (25%); **decision-critical re-verification recovers 100% at no extra trials**.
- **H5 is published as NOT_SUPPORTED:** random no-memory coverage reached 69%,
  above the 0.60 gate — random coverage beats a poisoned memory (0%) but not re-verification (100%).

**The finding:** a skipped trial is an unfalsifiable loss. The memory must be able to prove that a
trial happened, and re-running the record that alone justifies skipping an arm is the cheapest proof.
