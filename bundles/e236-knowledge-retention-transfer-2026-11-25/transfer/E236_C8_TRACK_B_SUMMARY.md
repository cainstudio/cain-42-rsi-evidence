# E236 c8 — Track B/B2 sealed result (3 fresh salts, 120 sealed tasks)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Preregistration PART1 `336f0ba46` (frozen 2026-11-25T00:34:25Z). Standalone verifier `transfer_verify.py`: **42/42** (both c8 tracks).

| Hypothesis | Result | Pooled exact McNemar (wins / losses) |
|---|---|---|
| H-B1 aligned_v2 > identity | SUPPORTED | 55 / 2 |
| H-B2 aligned_v2 > random mapping | SUPPORTED | 55 / 0 |
| H-B3 aligned_v2 > 2x compute | SUPPORTED | 53 / 3 |
| H-B4 6/6 functional coverage, no abstention, 3/3 salts | SUPPORTED | exact match was 6, 6, 5 |
| H-B5 target-side learner > scratch on target-only tasks | SUPPORTED | 57 / 0 (of 60) |
| H-B6 transfer + learner > learner (all tasks) | SUPPORTED | 57 / 8 |
| H-B7 no interference on shared tasks (secondary) | SUPPORTED | 0 / 2 |
| H-B8 repair_v2 >= E235 repair (secondary) | SUPPORTED | 0 / 0 |

**What this explains:** E235's "5/6 coverage" failure was exact-identity counting. Functionally, every salt covers 6/6 shared concepts. On salt 3, exact identity is 5/6 again, yet functional coverage is 6/6.

**Post-hoc finding (not preregistered, disclosed):** on the 60 target-only tasks, adding transferred macros to the target learner **lost 8 tasks and gained 0** (learner 57/60 → transfer + learner 49/60). Transferred content helps shared concepts and interferes with learning new ones within the same search budget. This is negative interference, and E238 should test it as a preregistered hypothesis.

**Limits:** constructed domains; the target learner uses target development data by design (it measures a learning procedure, not content transfer); same team; no external reviewer; engine source withheld at publication.
