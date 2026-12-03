# E269 — Final report: complete version-space identifiability

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Question
E268 capped Z3 at 20 models and recovered **37/48** 4-literal worlds, concluding the residual was selection among multiple covers. E269 asks: if the **complete** consistency-filtered version space up to 4 terms is enumerated, is the true mask the unique consistent rule? When it is not, can a few targeted membership queries separate the survivors?

## Design
- Fixed exact-length generator from E265-X, read-only and pinned.
- Sealed fresh salt: **48 primary** (4 terms × 3 literals), **48 secondary** (4 terms × 4 literals), **24 replication primary**; 160 train / 200 test.
- Arms: **complete_active** (exhaustive version space + disagreement queries, budget 16, pool 128), **complete_passive** (exhaustive, no queries), E268 `z3_20`, diagnostic `z3_300`, E265-X heuristic, accuracy-greedy, two-feature table, random.
- Frozen before any sealed E269 world: `eee809ad98886e36bc233d4cad2ad0eb51165fec49cef55157c80b81a1f5160c`. Membership queries use the constructed true rule and are costed.

## Results (exact-rule recovery)

| Arm | Primary 48 | Secondary 48 | Replication 24 |
|---|---|---|---|
| **complete_active** | **48/48** | **48/48** | **24/24** |
| complete_passive | 47/48 | 39/48 | 24/24 |
| E268 z3_20 | 47/48 | 44/48 | 24/24 |
| z3_300 (diagnostic) | — | 42/48 | — |
| E265-X heuristic | 45/48 | 42/48 | 24/24 |
| accuracy-greedy | 40/48 | 34/48 | 21/24 |
| table | 0/48 | 0/48 | 0/24 |

Mean accuracy, secondary: active **1.0000**, passive 0.9932, z3_20 0.9961, heuristic 0.9938, accuracy-greedy 0.9872, table 0.8220.

## Hypotheses

| Hypothesis | Verdict | Evidence |
|---|---|---|
| H1 active secondary ≥46/48 | **SUPPORTED** | 48/48 |
| H2 active > z3_20 | **NOT_SUPPORTED** | 48 vs 44; McNemar 4/0, p **0.0625**; accuracy diff +0.00385 (CI 0.00063..0.00802) |
| H3 passive secondary ≥40/48 | **NOT_SUPPORTED** | **39/48** — one short |
| H4 active resolves passive failures | **SUPPORTED** | 9/9 passive failures recovered (McNemar p 0.00195) |
| H5 primary + replication | **SUPPORTED** | 48/48 and 24/24 |
| H6 query efficiency | **SUPPORTED** | median 0, mean 0.46, max 2 |
| H7 checkpoint/resume | **SUPPORTED** | chain verifies, 120 rows |
| H8 external reviewer | **BLOCKED** | NOT OBTAINED |

## Verdict: **NOT_SUPPORTED** (pre-registered rule)

Two preregistered conditions failed:
- **H2** required McNemar p<0.05 against E268's capped Z3; active won **4–0**, p **0.0625**. The comparison is underpowered at 48 worlds.
- **H3** required passive completeness ≥40/48; it reached **39/48**, one world short.

The **descriptive** result is strong and consistent: complete_active recovered **48/48** primary, **48/48** secondary, **24/24** replication, with a **median of 0** and **max 2** queries; it recovered **all 9** worlds where passive completeness failed. The mechanism worked; the preregistered significance/threshold rule did not clear.

## Reconciliation with E268 (**post-hoc, not confirmatory**)
Running complete_active on E268's own 48 secondary worlds recovers **48/48**. E268's 37/48 was therefore **enumeration-cap-limited**, not an intrinsic selection ceiling. E268 remains published unchanged; this is a correction of its interpretation, not a rewrite of its evidence.

## Limits
- Constructed noise-free DNF; the true rule is inside the grammar.
- Membership queries are allowed and costed; this is not a no-query learner.
- H2 is underpowered (4 discordant pairs).
- Same team wrote generator, arms and verifier; self-generated key.
- No external reviewer; engine source withheld; public verification is record-level.
