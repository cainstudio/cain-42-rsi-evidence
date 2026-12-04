# MTH-2 — the corrected equal-budget comparison (and an erratum on MTH-1)

**Verdict: `PARTIAL`** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

## Erratum (published, not rewritten)
MTH-1's **close-field** comparison was **not** at equal budget: uniform spent 4×100 = **400**
evaluations and halving 4×20+2×80+2×160 = **700**. Its dominant-field comparison *was* equal
(700/700). MTH-1's close-field "advantage" is therefore confounded by 75% more budget and must
not be cited as a methodology effect. The MTH-1 bundle (OMEGA-000000959) is preserved unchanged;
its public claim status is changed to `CONFOUNDED_BY_ERRATUM`.

## This study
Same question, **700 evaluations per arm at every field**, held out on two paraphrase families
(`unseen_b` and `order`) that neither method selects on. 8 seeds × 2 salts.

| held-out family | alpha Δ | beta Δ | wins / losses |
|---|---|---|---|
| order | +0.0000 | -0.0435 | 2 / 4 |
| unseen_b | +0.0000 | +0.0128 | 4 / 3 |

The sign test on `order` gives **p = 0.6875**: at equal budget the
method advantage **does not replicate** on the unfamiliar family. That is the corrected result.

## Inheritance (the part that does hold)
`INHERITED_METHODOLOGY.json` (signed, plan = 4×25 → 2×150 → 2×150, budget 700) was executed by a
**separate OS process**, which returned the same winner as the local run:
`SYNONYM` = `SYNONYM`, 700 evaluations. Storing a method is not
inheriting it; a second process reproducing the choice is.

## Limits
- the held-out families are paraphrases of the same benchmark (CLADDER), not independent domains
- close field of four near-tied operator sets; the dominant-field null from MTH-1 is not re-run
- the method definition is data (a plan), not learned code; inheritance is reproduction of a plan
- single host; no external reviewer

## Verify
    python3 verify_mth2_offline.py .
