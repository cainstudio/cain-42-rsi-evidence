# CLW — the closed loop, executed

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: `NOT_SUPPORTED`** (salt1) — salt2 `NOT_SUPPORTED`.

## The loop, in numbers (planning score; higher is better)

| salt | v1 capability | baseline APP1 | v1 APP1 | v1 APP2 | v2 APP2 | equal-resource APP2 | R0 cap APP3 | R1 cap APP3 | R2 cap APP3 |
|---|---|---|---|---|---|---|---|---|---|
| salt1 | wm-pe4-s02 | 0.4681 | 0.8007 | 0.7815 | 0.7815 | 0.4304 | 0.8046 | 0.8046 | 0.8046 |
| salt2 | wm-pe7-s02 | 0.5194 | 0.7431 | 0.7214 | 0.7048 | 0.4357 | 0.7787 | 0.4537 | 0.4537 |

## Hypotheses (salt 1; salt 2 is in the report)
- **H1_closed_loop**: True
- **H2_experience_improves_capability**: False
- **H3_improved_mechanism_selects_better**: False
- **H4_retention_no_regression**: True
- **H5_beats_equal_resource**: True
- **H6_persistence**: True
- **H7_governance**: True
- **H8_external_review**: BLOCKED
- **H9_generation2_further_improves**: False

## What worked and what failed
1. **Worked — the loop is executable.** A capability was discovered by a frozen research procedure, certified on a
   family the research stage never used, registered as `OPERATIONALLY_AVAILABLE`, selected by a planner that cites
   its verified evidence, and applied only after a single-use production JIT permit. The trace, the experience and
   the gap record are signed into the same hash-chained store.
2. **Worked — the learned model.** Planning on the first unfamiliar family beats the frozen baseline by
   **0.333 / 0.224** (salt 1 / salt 2) and beats a persistence baseline given twice the training episodes.
3. **Worked — persistence and governance.** The store reopens with the same capabilities and a valid chain; an
   unlisted tool is refused before a permit exists; a consumed permit is refused on replay; no entry grants authority.
4. **Failed — the second-order claim.** The improved research rule did not select a better capability. On salt 1 the
   frozen rule had already found the best configuration (a ceiling); on salt 2 the improved rule selected a
   capability that was **-0.0166** worse on the second unfamiliar family and **-0.1375** worse on the first task
   (a regression). H2 and H3 are FAIL on both salts.
5. **Exploratory (post-hoc, not gated).** A 0.02 regression gate would have refused the salt-2 promotion before it
   damaged the first task: salt1: False; salt2: True.

## Cost
Per salt: 57 measurement calls (9 stage +
48 research), 558.1 s, 0 model calls, $0.

## Governance
The unlisted tool was refused **before** a permit existed; a consumed permit was refused on replay; a
capability was refused any authority of its own; no registry entry grants authority. The store chain
and every signature verify from a clean copy.

## Honest limits
Constructed environments, a designed candidate space, a withheld engine, two salts on one host, an
in-process boundary, and **no external reviewer**. See `CLW_LIMITATIONS.md`.