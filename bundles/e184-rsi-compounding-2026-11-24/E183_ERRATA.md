# E183 errata — E183 is EXPLORATORY, not confirmatory

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## 1. Freeze order
`E183_HYPOTHESIS_RESULTS.json` was written at **2026-11-24T15:51:24Z**; the preregistration freeze was written at **2026-11-24T15:53:09Z**.
The freeze came **after** the results. E183 is therefore **exploratory**, and no E183 number is presented as a
confirmatory result. The confirmatory test is **E184**.

## 2. Two different runs — both kept
| Run | Sealed tasks | Sealed curve (G0→G4) | Per-step (G1/G0, G2/G1) | Cumulative G2/G0 |
|---|---|---|---|---|
| A | 12 | 0.416667 → 0.5 → 0.666667 → 0.666667 → 0.666667 | 1/0 p=0.5; 2/0 p=0.25 | 3/0 p=0.125 |
| B | 24 | 0.333333 → 0.416667 → 0.541667 → 0.541667 → 0.541667 | 2/0 p=0.25; 3/0 p=0.125 | 5/0 p=0.03125 |

**What changed:** the sealed set grew from **12 to 24 tasks** (seeds 500–502 → 500–505 per concept count). The
domain, four concepts, solver, budget, generation and promotion rules were unchanged. The C04 task-count text
was corrected from 12 to 24. The change was made after seeing Run A, so Run B is a rerun, not confirmation.
A third, earlier design iteration (random primitive strings) produced 0.25 → 0.333 → flat; it is recorded as a
design iteration, not evidence for the final engine.

## 3. Task-count inconsistency
C04 said "12 sealed tasks" while the compounding section used 24. The correct number for Run B is **24**;
Run A is the earlier **12**-task run. Both are in the bundle.

## 4. Per-step tests
Neither run has a significant individual step. The only p<0.05 is the **cumulative** G2-vs-G0 comparison in
Run B (5 vs 0, p=0.03125). That is not evidence of compounding at each step.

## 5. The diagnosis finding
C01 precision **0.41**, recall **0.39**. This converges with E179's exploratory mechanism study: E179's
generation 1 missed the largest available improvement (`halving`) because its diagnosis only flags patches that
match observed errors. Both point to the same blind spot: diagnosis-guided search misses improvements that do
not look like the observed failure. That convergence is the interesting finding, not a rescue of the curve.

## 6. Confirmatory test
**E184** (E180–E182 belong to the Claude Code session): a new preregistration frozen before the run, fresh salts
committed by hash, **3 independent replications**, **48 sealed tasks per replication (144 total)**, per-step
McNemar and a pooled test. E184 is published whatever it shows. The 15:56Z E183-C preregistration was not run;
it is marked SUPERSEDED.

## Limits
Constructed four-concept compositional domain; same team; no external reviewer; no model calls; one host.
E183 remains a useful engineering audit of 12 RSI features (11/12 pass; diagnosis is the gap), not a
confirmatory compounding result.
