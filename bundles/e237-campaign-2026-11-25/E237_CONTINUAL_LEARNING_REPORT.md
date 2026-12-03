# E237 — Continual learning report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## What E237 measured

E237 measured **capability retention across a process boundary**, not continual learning across tasks.

| Check | Result |
|---|---|
| Sealed capability before the SIGKILL | A 25/48, B 10/48, B-scratch 13/48 |
| Sealed capability after resume | identical (same payload hashes and witnesses) |
| Committed work lost | 0 |
| Duplicate effects | 0 |
| In-flight episode recovered | 1 (`B:g0`) |

This is a real result: a durable organism did not forget what it had committed when its process died. It is **not** a continual-learning result, because the task distribution did not change and no new family was acquired after the restart.

## What E236 is testing (not published, not claimed)

E236's Track A/C learns six families in sequence and re-evaluates every arm on all six families after every stage, with arms for frozen, 2× compute, replace, naive union, consolidated store and a poisoned store. At the audit it was **in flight**: PART1 frozen at 2026-11-25T00:34:25Z, c8 tracks only, no sealed result. E237 does not report its numbers.

## Inherited continual-learning evidence

| Evolution | Finding |
|---|---|
| E232 | G5 continual knowledge **PARTIAL**; no sealed retention claim |
| E157 | memory M2–M5 about **−0.04** vs M0; no held-out memory gain |
| E169 | document-accuracy endpoint changed the RSI result; H-family quality tied |
| 2026 literature | self-evolving agents frequently **erode** earlier capabilities (DREAM Lab); archives/hidden evaluations are partial mitigations |

## Failure modes the organism must survive

1. **Catastrophic forgetting** when a new family overwrites the library.
2. **Negative transfer** when a prior library is carried into an unrelated family (E237 saw −3 tasks).
3. **Memory poisoning** when an unverified item is admitted (not tested in E237; E157/E236 quarantine does).
4. **Retrieval competition** when many items compete for a fixed budget.
5. **Distribution shift** where old knowledge is no longer applicable.
6. **Restart loss** — the one failure E237 rules out for committed effects.

## Gate status

**G05 continual learning and retention: PARTIAL.** Retention across restart is **PASS**; retention across six families and distribution shift is **not yet established** (E236 pending). A claim of continual learning would require: sealed acquisition of family N+1, non-regression on families 1..N, a poison/consolidation control, and a fresh-salt replication. None of that exists yet for E237.

## Next

Once E236 publishes, E237's durable store should host the same six-family sequence, so the retention question is answered on a substrate that cannot silently lose a checkpoint. That is the highest-value combination of the two evolutions.
