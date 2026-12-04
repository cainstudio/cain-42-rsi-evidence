# E341 — Re-read or split? (public summary)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Under a noisy label oracle, two policies can rescue a count-only audit, and they do different
things.

- **1% noise — selective re-read wins.** One read, two more only on disagreement, then the
  median: **99.2% detection, 4.2% false refusals**,
  at **38%** of the label reads of a full
  three-read audit. Static ±1 tolerance looked cheap (0.8% refusals) and detected only
  **66.9%**.
- **5% noise — nothing at group level restores liveness.** Three-read median: 99.7% detection
  but **61.0%** of true claims refused. Splitting a flagged
  group to its rows cuts that to **49.4%** at
  **99.8%** detection — better, and still costly.

The practical rule: re-read when the counter is nearly exact, split when it is not, and never
use a tolerance to paper over noise.

Verdict **REREAD_BOUNDARY_SUPPORTED**: all seven gated hypotheses passed.
