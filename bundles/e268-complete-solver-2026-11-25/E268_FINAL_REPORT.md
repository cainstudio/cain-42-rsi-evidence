# E268 — Final report: complete SAT/ILP exact cover on the fixed DNF generator

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Question
E265-X's consistency-first exact cover left a residual (1/48 primary, 6/48 secondary on one salt). Is that residual caused by **incomplete heuristic search**, or is it **intrinsic to the identification target**?

## Design
- Fixed exact-length generator from E265-X, imported read-only and pinned by SHA-256.
- Sealed: **48 primary** (12 features, 4 terms × 3 literals), **48 secondary** (4 terms × 4 literals), **24 replication primary** on a fresh salt. 160 train / 200 test per world.
- Arms: **Z3 complete SAT exact cover** (consistency-filtered, same rank split), E265-X `exact_cover`, `consistent_greedy`, `accuracy_greedy`, two-feature table, random.
- Preregistration frozen **before** any sealed world: `55b78217da11b4bae29ac6f0bc368fe60280640f19875a0512e40419cc21b13d`. Checkpoint/resume; salt committed before use and revealed only in the run report.

## Results (exact-rule recovery)

| Set | Z3 | exact_cover | consistent_greedy | accuracy_greedy | table | random |
|---|---|---|---|---|---|---|
| Primary 48 | **48/48** | 48/48 | 45/48 | 43/48 | 0/48 | 0/48 |
| Secondary 48 | **37/48** | 42/48 | 34/48 | 31/48 | 0/48 | 0/48 |
| Replication 24 | **24/24** | 24/24 | 23/24 | 21/24 | 0/24 | 0/24 |

Mean accuracy (primary): Z3 **1.0000**, exact_cover 1.0000, accuracy_greedy 0.9931, table 0.7855.

## Hypotheses

| Hypothesis | Verdict | Evidence |
|---|---|---|
| H1 primary exact ≥44/48 | **SUPPORTED** | 48/48 |
| H2 beats accuracy-greedy | **SUPPORTED** | 48 vs 43; McNemar 5/0, p 0.03125; accuracy diff +0.0069 (CI 0.0017..0.0136) |
| H3 secondary exact ≥40/48 | **NOT_SUPPORTED** | 37/48 |
| H4 replication ≥22/24 | **SUPPORTED** | 24/24 |
| H5 Z3 closes the gap over E265-X heuristic | **NOT_SUPPORTED** | 0 vs 0 discordant on primary; Z3 37 vs heuristic 42 on secondary |
| H6 checkpoint/resume | **SUPPORTED** | chain verifies, 120 rows |
| H7 external reviewer | **BLOCKED** | NOT OBTAINED |

## Verdict: **NOT_SUPPORTED** (pre-registered rule)

The complete solver did **not** close the gap. On 3-literal worlds it matches the heuristic exactly (48/48 and 24/24); on 4-literal worlds it is **worse** (37 vs 42) because it selects among multiple consistent covers. The residual is therefore **not search incompleteness**.

## Diagnostic
- A consistent 4-term cover **exists in all 48 secondary worlds**; all **11** Z3 failures are `MULTIPLE_COVERS_RANKING`, not missing covers.
- **Exploratory (post-hoc, not preregistered):** raising enumeration from 20 to 300 models recovers **3 of 11** failures (40/48), still below the heuristic 42/48. The cap matters, but selection remains the bottleneck.
- Therefore the next lever is **identifiability / selection**, not a faster SAT solver.

## Limits
- Constructed noise-free DNF; the true rule is inside the candidate grammar.
- The E265-X generator and arms are another session's sealed work, imported read-only and pinned.
- 20-model enumeration was preregistered; 300 is exploratory.
- Same team wrote generator, arms, analysis and verifier; self-generated key (integrity, not identity).
- No external reviewer; no third-party audit.
- Engine source withheld under the IP rule; the public verifier checks the record, not re-execution.

## Resources
0 model calls, $0 API. 120 sealed worlds. Elapsed run recorded in `E268_RUN_REPORT.json`.
