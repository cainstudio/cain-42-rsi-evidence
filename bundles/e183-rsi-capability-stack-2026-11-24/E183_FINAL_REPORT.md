# E183 — EXPLORATORY, not confirmatory: the RSI Capability Stack

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

> **Status: exploratory.** The sealed set changed from 12 to 24 after the first run, and the freeze came after
> the results. No E183 number is a confirmatory claim. The confirmatory study is **E184**.

## Capability audit — 11/12
The stack was audited on 12 RSI features. **11/12 passed.**
The honest failure is **failure diagnosis (C01)**: precision 0.41, recall 0.39. It predicts macro-help on G0
failures, but the final library does not solve every predicted task.

| ID | Feature | Result |
|---|---|---|
| C01 | failure diagnosis | FAIL — precision 0.41, recall 0.39 (predict macro-help on G0 failures) |
| C02 | macro proposal | PASS — 11 macros proposed |
| C03 | isolation (AST allowlist) | PASS — import os refused; benign function accepted |
| C04 | independent sealed evaluation | PASS — 12 sealed tasks, new compositions, disjoint seeds |
| C05 | compute control | PASS — frozen library at 2x budget each generation |
| C06 | promotion gate | PASS — each generation promoted or rolled back |
| C07 | rollback path | PASS — generation 3/4 rolled back after no sealed gain |
| C08 | rollback exactness | PASS — duplicate-macro candidate 0.5417 <= parent 0.5417; parent kept |
| C09 | capability retention | PASS — all G0-solved sealed tasks remain solved |
| C10 | compounding | PASS — sealed curve [0.333333, 0.416667, 0.541667, 0.541667, 0.541667] |
| C11 | persistence | PASS — checkpoint save/load hash and library match |
| C12 | kill switch | PASS — kill before generation 1; library remains the frozen 12 primitives |

## Two exploratory runs
| Run | Sealed | Curve | Per-step G1/G0, G2/G1 | Cumulative G2/G0 | 2× control |
|---|---|---|---|---|---|
| A | 12 | 0.416667 → 0.5 → 0.666667 → 0.666667 → 0.666667 | 1/0 p=0.5; 2/0 p=0.25 | 3/0 p=0.125 | flat 0.4167 |
| B | 24 | 0.333333 → 0.416667 → 0.541667 → 0.541667 → 0.541667 | 2/0 p=0.25; 3/0 p=0.125 | 5/0 p=0.03125 | flat 0.3333 |

The only p<0.05 is the **cumulative** Run B comparison (5 vs 0, p=0.03125). **No individual step is significant.**
Run B was run after Run A, with a larger sealed set; it is a rerun, not confirmation.

## What is real
- The stack runs the full loop: diagnosis, macro proposal, AST isolation, independent sealed evaluation, a
  compute control, a promotion gate, exact rollback, retention, persistence, kill switch and governance.
- Compounding is **suggested** by the cumulative curve but **not established** per step.
- Diagnosis is the open capability. This matches E179's generation-1 blind spot: diagnosis-guided search misses
  improvements that do not look like the observed failure.

## Limits
Constructed four-concept compositional domain; 12/24 sealed tasks in E183; same team; no external reviewer; no
model calls; one host. E183 is an engineering audit, not a confirmatory compounding result. The confirmatory
test is **E184** (fresh salts, 3 independent replications, 48 sealed tasks each).
