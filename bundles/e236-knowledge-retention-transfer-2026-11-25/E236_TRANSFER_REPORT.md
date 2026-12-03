# E236 — Transfer (Track B/B2, session c8)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

3 fresh source/target salt pairs, 120 sealed target tasks pooled, exact McNemar with Holm. Full detail: `transfer/E236_C8_TRACK_B_SUMMARY.md`.

| hypothesis | verdict | wins vs losses |
|---|---|---|
| H-B1 | SUPPORTED | 55 vs 2 |
| H-B2 | SUPPORTED | 55 vs 0 |
| H-B3 | SUPPORTED | 53 vs 3 |
| H-B5 | SUPPORTED | 57 vs 0 |
| H-B6 | SUPPORTED | 57 vs 8 |
| H-B4 | SUPPORTED | — |
| H-B7 | SUPPORTED | 0 vs 2 |
| H-B8 | SUPPORTED | 0 vs 0 |

Three claims, measured separately as the directive asks:
1. **Knowledge transfer (content):** SUPPORTED. Aligned transferred macros beat identity, random mapping and 2× compute.
2. **Learning-procedure transfer:** SUPPORTED. A target-side learner (no transferred content) beats scratch on target-only tasks (H-B5).
3. **Research-strategy transfer:** not tested in E236.

**E235's failure explained:** its "5/6 coverage" counted exact identity. Functional coverage is 6/6 on every salt.

**Negative transfer (post-hoc, disclosed):** on the 60 target-only tasks, adding transferred content to the learner **lost 8 and gained 0** (57 → 49). Transferred knowledge competes for search budget with what must be learned new. Reported as prominently as the positive result; E238 is to test it as a preregistered hypothesis.
