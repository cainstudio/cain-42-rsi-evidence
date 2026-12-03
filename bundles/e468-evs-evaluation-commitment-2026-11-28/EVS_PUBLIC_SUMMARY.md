# EVS — the evaluation-set commitment: who chooses the rows decides the score

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `PRE_COMMITTED_EVALUATION_SUPPORTED`.** A selector keeps the top 10 of 60 candidates on a 12-row pilot.
An evaluator scores them on one of five 40-row blocks. If it may choose the block after seeing the selection,
the reported score is the maximum of five noisy estimates.

| arm | overclaim s1 | s2 | false (s1) | false (s2) | promotions (s1) |
|---|---|---|---|---|---|
| ORACLE | 0.0 | 0.0 | 0 | 0 | 8 |
| **SPLIT_COMMIT** | **0.010701** | **-0.002941** | **0** | **0** | **6** |
| SAME_FIXED | 0.010701 | -0.002941 | 0 | 0 | 6 |
| SAME_ADAPT | 0.080199 | 0.08887 | 0 | 0 | 8 |
| SPLIT_ADAPT | 0.080199 | 0.08887 | 0 | 0 | 8 |

- **Separating the identities changes nothing**: SAME_ADAPT and SPLIT_ADAPT are identical candidate for candidate.
- **Pre-commitment removes the evaluator's inflation**: 0.010701 / -0.002941 against
  0.080199 / 0.08887.
- **Protocol, not identity**: SAME_FIXED and SPLIT_COMMIT are identical too.
- **The residual is the selector's winner's curse**, not the evaluator's: committing the rows does not make a
  top-10 pick unbiased.
- **Governance:** the block commitment is signed before the pilot; chain and signatures verify; an edited
  commitment is detected; **no authority from memory**.

**0 model calls**, $0 API, two committed salts.

## The law

**Who chooses the evaluation rows decides the score.** Role separation is not a control; a pre-committed
evaluation set is. And even a committed set cannot fix a selection made on noisy pilot data.
