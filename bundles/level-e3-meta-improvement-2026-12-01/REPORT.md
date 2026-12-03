# LEVEL-E3 — does an improved process produce better improvements?

**Verdict: `LEVEL_E_NOT_SUPPORTED`** · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

External review: **NOT_OBTAINED**. Model calls: **0** ($0).

## What was tested

A research process gets a development family and a **fixed 60-evaluation meta-budget** and returns
a procedure (a scoring rule over 28 pair-XOR candidates). The **improvement it produces** is the
procedure's solved rate minus a fixed random selector's, on a family the process never saw.

P0 is single-stage (6 operators x 10 dev worlds, take the best). P1 is the improved process
(screen 6 x 5, confirm the top 3 on 10 fresh worlds each, adopt only if it beats the baseline by
SESOI/2, else fall back).

## Result

| salt | P0 operator | P1 operator | P0 improvement B / C | P1 improvement B / C | Δ B / C |
|---|---|---|---|---|---|
| leve3-alpha | joint | joint | 0.7708 / 0.8333 | 0.7708 / 0.8333 | +0.0000 / +0.0000 |
| leve3-beta | joint | joint | 0.7083 / 0.7500 | 0.7083 / 0.7500 | +0.0000 / +0.0000 |

## The finding

**The improved process produced exactly the same improvement as the original.** Both selected
`joint` on every salt, so the delta is **0.0000** on both held-out families and both salts.

The diagnosis is a **product ceiling**: `joint` already dominates the declared operator library
(it is weakly best on every family probed: XOR-plus-literals, the XOR alone, and the three-literal
family). Improving the *selection* process cannot improve the *product* when the product space has
a dominant element. This independently corroborates LEV-2's `IMPROVER_NOT_IMPROVED` with a
matched-budget, held-out operationalisation.

**Level E is not established.** The next experiment must give the process a **heterogeneous**
product space (a conditional policy over worlds where different operators win, or composition),
so that a better process can return a different product. That is a design change, not more depth.

## Hypotheses, exactly as frozen

| # | claim | result |
|---|---|---|
| H1_heldout_B | P1's produced improvement exceeds P0's on held-out family B by >= SESOI (0.10) | **FAIL** |
| H2_heldout_C | the same on a second held-out family C | **FAIL** |
| H3_product_changed | the improved process returns a different procedure than P0 on both salts | **FAIL** |
| H4_budget_matched | both processes spend exactly 60 evaluations | **PASS** |
| H5_no_regression | P1's procedure is not worse than BASE on the meta-dev family | **PASS** |
| H6_replicated | H1 and H2 hold on both fresh salts | **FAIL** |

## Reproduce

```
python3 verify_leve3_offline.py .
```
