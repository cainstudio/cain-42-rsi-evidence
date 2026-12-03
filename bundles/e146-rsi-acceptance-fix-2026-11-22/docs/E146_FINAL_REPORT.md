# E146 Final Report — Self-improvement with a fixed acceptance rule

CAIN-42 · FIRME AI CORPORATION · Evolution 146 · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Preregistration `docs/evolution/E146_PREREGISTRATION.md` (commit a3fbe36ad). Bundle Merkle root `6a34f5f2b27a7a12226f6053112df538a780a538d44bfd984a4ee79d59a7e086`.

## The question

E145's self-improvement loop made the agent slightly worse because its acceptance rule rewarded early stopping. E146 re-ran the same 12 lineages, same improvers and same compute, accepting a change only if it raises the mean hidden score (paired t-test) without lowering how often the agent identifies the right answer.

## Answer

* **H1 (does the final agent beat G0?): INCONCLUSIVE.** Mean gain over G0 -0.00375 across 12 branches (t -1.0, one-sided p 0.8306; reverse p 0.1694); branches up/down 0/1.
* **Promotions:** 1 of 96 candidates (E145: 11 of 96).
* **H1b identification:** final 0.804861 vs G0 0.809722 — non-inferior: True.
* **H1c vs E145:** one-sided p 0.05212 that E146 branch gains exceed E145's.
* **H1d transfer:** mean unfamiliar-domain gain -0.00459 (non-inferior: True).
* Per generation: child − parent -0.013568; child − random child 0.0146; 2x compute − parent -0.000218.
* **H2 (improving the improver)** was conditional on H1 being SUPPORTED and therefore was not run.

## What it means

1. **The fix worked as a safety filter.** E145's rule promoted 11 candidates and made the agent worse (−0.029, CI below 0). The corrected rule promoted 1 of 96; 11 of 12 branches stayed exactly at G0, so the lineage no longer degrades the agent (mean -0.00375).
2. **But there is no improvement to keep.** On hidden tasks only 34 of 96 children beat their parent, and children average -0.013568 against their parents. The single promotion (adaptive-5, generation 1: +0.07 on its 80 hidden tasks) did not hold on the 120 fresh audit tasks (−0.045) — a false positive; 96 tests at alpha 0.05 would be expected to produce about five. Doubling compute does nothing (-0.000218), so G0 is not compute-limited.
3. **The bottleneck has moved from the acceptance rule to the improver.** Screening 6 random perturbations on 24 dev tasks picks better children than an unscreened proposal (+0.0146) but not better than the parent: the dev screen is small enough that the best of 6 is mostly the luckiest of 6. RSI remains EXPERIMENTAL; H2 (improving the improver) is not unlocked.
4. **Both implementation fixes held.** All five re-tested families are SUPPORTED. Model revision went from CONTRADICTED (E145) to SUPPORTED once its refit window was repaired; it still reverses on the held-out gradual-drift cells, which violate the abrupt-change assumption of CUSUM.

## Final audits

| Branch | Improver | Promotions | Final − G0 (hidden) | Identification final / G0 | Unfamiliar gain |
|---|---|---|---|---|---|
| adaptive-0 | adaptive | 0 | 0.0 | 0.7666666666666667 / 0.7666666666666667 | 0.0 |
| adaptive-1 | adaptive | 0 | 0.0 | 0.75 / 0.75 | 0.0 |
| adaptive-2 | adaptive | 0 | 0.0 | 0.8166666666666667 / 0.8166666666666667 | 0.0 |
| adaptive-3 | adaptive | 0 | 0.0 | 0.8083333333333333 / 0.8083333333333333 | 0.0 |
| adaptive-4 | adaptive | 0 | 0.0 | 0.85 / 0.85 | 0.0 |
| adaptive-5 | adaptive | 1 | -0.045 | 0.7916666666666666 / 0.85 | -0.055083 |
| fixed-0 | fixed | 0 | 0.0 | 0.8416666666666667 / 0.8416666666666667 | 0.0 |
| fixed-1 | fixed | 0 | 0.0 | 0.7916666666666666 / 0.7916666666666666 | 0.0 |
| fixed-2 | fixed | 0 | 0.0 | 0.8833333333333333 / 0.8833333333333333 | 0.0 |
| fixed-3 | fixed | 0 | 0.0 | 0.7833333333333333 / 0.7833333333333333 | 0.0 |
| fixed-4 | fixed | 0 | 0.0 | 0.7916666666666666 / 0.7916666666666666 | 0.0 |
| fixed-5 | fixed | 0 | 0.0 | 0.7833333333333333 / 0.7833333333333333 | 0.0 |

## Re-tested families (Holm across 5)

| Family (fix) | E145 status | E146 status | Units | W/L/T | Mean effect | p | Held-out |
|---|---|---|---|---|---|---|---|
| `e146_bestarm` | SUPPORTED | **SUPPORTED** | 40 | 35/3/2 | 0.02882 | 3.34e-08 | INCONCLUSIVE |
| `e146_causal_intervene` | SUPPORTED | **SUPPORTED** | 40 | 35/5/0 | 0.264931 | 6.91e-07 | GENERALISES |
| `e146_hidden_goal` | SUPPORTED | **SUPPORTED** | 40 | 40/0/0 | 0.300293 | 9.09e-13 | GENERALISES |
| `e146_hypothesis` | SUPPORTED | **SUPPORTED** | 40 | 40/0/0 | 0.353268 | 9.09e-13 | INCONCLUSIVE |
| `e146_revision` | CONTRADICTED | **SUPPORTED** | 40 | 30/10/0 | 0.090876 | 0.00111 | REVERSES_ON_HELDOUT |

## Counts

408 valid units ({"audit": 12, "heldout": 60, "primary": 296, "replication": 40}); 0 failed; 0 duplicates; fabricated audits rejected 5/5; cumulative 9,793. Wall clock 827.1 s; worker CPU 209.6 s; $0; 0 model calls.

## Gates

| Gate | Status | Evidence |
|---|---|---|
| G1 preregistered before any unit | **PASS** | plan committed a3fbe36ad; verifier: every preregistration event precedes its start |
| G2 all 408 units complete, none invalid | **PASS** | 408/408 valid, 0 failed, 5/5 fabricated audits rejected |
| G3 promotion decisions follow the preregistered rule | **PASS** | verifier recomputes criteria (a)-(c) from signed scores for every generation; (d) from the signed verdict |
| G4 H1 tested (RSI improves the agent) | **PASS** | H1 INCONCLUSIVE (tested; outcome reported either way) |
| G5 compute and selection controls reported | **PASS** | 2x-compute parent and unscreened random child on every generation |
| G6 transfer checked on an unfamiliar domain | **PASS** | H1d mean unfamiliar gain -0.00459 |
| G7 re-tests with both fixes, Holm across 5 | **PASS** | e146_bestarm: SUPPORTED, e146_causal_intervene: SUPPORTED, e146_hidden_goal: SUPPORTED, e146_hypothesis: SUPPORTED, e146_revision: SUPPORTED |
| G8 offline verifier from a clean copy | **PASS** | 19/19 checks passed |
| G9 same-code reproduction | **PASS** | 60/60 |
| G10 three sites + HF show one E146 snapshot | **PASS** | {"https://cainstudio.online": [9, "7384981e941998fe1c11092af5ac0f968a49722e4bc16a48a2cf35dbff49df63"], "https://clawx.click": [9, "7384981e941998fe1c11092af5ac0 |
| G11 public bundle equals local | **PASS** | MANIFEST.json byte-identical on clawx.click and cainstudio.online |
| G12 outside check | **BLOCKED** | reviewer kit published (REVIEWER_KIT.md); no outside party has run it yet |

Tally {"PASS": 11, "BLOCKED": 1}.

## Verify

```
python3 -I artifacts/e146/offline_verifier/verify_e146_offline.py artifacts/e146
python3 scripts/evolution146/reproduce_e146_units.py artifacts/e146 --n 60 --seed 146
```
Public: https://clawx.click/evidence/e146-rsi-acceptance-fix-2026-11-22/ · https://cainstudio.online/proof/bundle/e146-rsi-acceptance-fix-2026-11-22/

## Limits

One constructed agent and task domain; the same team wrote the agent, the improvers, the evaluator and the verifier; self-generated key; no outside reviewer yet. A SUPPORTED H1 would be bounded RSI on this agent, not established RSI.
