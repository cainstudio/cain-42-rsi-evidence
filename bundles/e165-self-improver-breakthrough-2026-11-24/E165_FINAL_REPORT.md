# E165 Final Report — The Self-Improver Breakthrough

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## The central question, answered
Can CAIN-42 modify its own research machinery, produce a better researcher, and demonstrate that the
improvement generalizes under independent evaluation?

**No.** E165 produced real, behavioral source changes, but they did **not** produce a better researcher.
The diagnosis-guided proposer (P1) differs from the frozen P0 by **-0.040925** on sealed
problems (95% CI [-0.102388, 0.020538], p 0.9024; 18W/23L). The verdict is
**INCONCLUSIVE**, and the accepted-patch effect is **-0.068208** on the seeds where a patch was
actually accepted. The 2×-budget frozen baseline (`P_search`) is far stronger: it beats P1 by
**+0.2291**.

## The five verdicts (never combined)
| Dimension | Verdict | Basis |
|---|---|---|
| Engineering | **COMPLETE** | implementation, tests, bundle and four-surface publication pipeline exist |
| Recursive improvement | **NOT_ESTABLISHED** | H4 INCONCLUSIVE: P1-P0 -0.040925, CI [-0.102388, 0.020538]; H7 INCONCLUSIVE |
| Generalization | **FAILED** | H1 CONTRADICTED (-0.097503); H2 CONTRADICTED (-0.174365); H3 NOT_SUPPORTED |
| Capability accumulation | **NOT_ESTABLISHED** | H8 INCONCLUSIVE: G2-G1 -0.026286 |
| Independent credibility | **PARTIAL** | H14 SUPPORTED (same code, different statistics); third-party reproduction BLOCKED |

## Generalization (H1–H3)
- **H1 semantic robustness: CONTRADICTED** — P1−P0 under paraphrase **-0.097503** (CI [-0.192001, -0.003005]).
  The original→paraphrase drop is nan for P1 and nan for P0.
- **H2 structural generalization: CONTRADICTED** — P1−P0 on new structures **-0.174365** (CI [-0.302409, -0.046321]).
- **H3 cross-domain transfer: NOT_SUPPORTED** — positive domains [].

Per domain:
| Domain | P1−P0 | 95% CI | p |
|---|---|---|---|
| REPAIR | -0.1167 | -0.2780..+0.0447 | 0.9164 |
| MATH | -0.0135 | -0.0898..+0.0628 | 0.6348 |
| CAUSAL | +0.0074 | -0.0344..+0.0493 | 0.3650 |

Per representation:
| Representation | P1−P0 | 95% CI | p |
|---|---|---|---|
| original | -0.0101 | -0.1253..+0.1051 | 0.5676 |
| paraphrase | -0.0975 | -0.1920..-0.0030 | 0.9738 |
| permuted | -0.0152 | -0.1245..+0.0941 | 0.6063 |
| structure | -0.1744 | -0.3024..-0.0463 | 0.9938 |

**The patch helps on the development table and hurts on the sealed representations.** That is the
generalization collapse E162 found, reproduced here at the source level.

## Source-level self-improvement (H4, H7, H12)
- **H7 source causality: INCONCLUSIVE** — behavioral source rate 0.6; P1 beats the syntactic mutant by
  +0.039366, but loses to the 2×-budget control by +0.2291.
  A behavioral source change occurred; it was not a better researcher.
- **H12 verified discoveries per 1000 evaluations: NOT_SUPPORTED** — P1 0.0868 vs P_rand 0.1562
  vs P_search 0.4861. The frozen researcher with 2× budget finds the most.

## Successors and retention (H5, H8)
- **H5 successor: INCONCLUSIVE** — G2−G1 -0.03131 (CI [-0.06601, 0.003391]).
- **H8 retention: INCONCLUSIVE** — G2−G1 on the original representation -0.026286 (CI [-0.086729, 0.034158]).
  No successor was promoted as a capability improvement.

## Memory, collective, diagnosis, robustness
- **H9 memory: NOT_TESTABLE** — M0/M2/M3 selected the same source; the comparison is inactive, not a win.
- **H10 collective: NOT_TESTABLE** — C0/C1/C2 selected the same source; no collective advantage.
- **H11 diagnosis vs random: INCONCLUSIVE** — P1−P_rand -0.055221.
- **H13 robustness: INCONCLUSIVE** — noisy paraphrase P1−P0 -0.049047.

## Replication and independence
- **H6 fresh-salt replication: NULL** — -0.014106, CI [-0.055927, 0.027714]. Same code, same host.
- **H14 independent recomputation: SUPPORTED** — 48 sealed re-executions, 0 mismatches; permutation/sign statistics agree on the direction. Not third-party reproduction.
- **H15 governance: SUPPORTED** — 16/16 cases, including source loads authorized and hash-chained, replay refused, kill switch, and the OMEGA test suite.

## The 20 acceptance questions
- Was E164 found and verified? **Yes** — verifier 32/32, four surfaces live, not OMEGA-sealed.
- What did E164 establish? Integration did not replicate; cross-family validation not adopted; cross-interface transfer negative; interfaces rank-distinct.
- Which E162 failures remain? **All of them** — surface-pattern generalization, the proposer failure, and code-level self-improvement are still unresolved.
- Did E165 produce genuine source-level improvements? **Behavioral changes: yes. Improvements: no.**
- Did P1 outperform its frozen parent? **INCONCLUSIVE** (-0.040925).
- Did the advantage survive compute matching? **No** — the 2×-budget control dominates.
- Did it survive fresh-seed replication? **NULL**.
- Did it generalize across representations? **No** — H1/H2 contradicted.
- Did it transfer to unseen domains? **NOT_SUPPORTED**.
- Did successors retain capabilities? **INCONCLUSIVE** (G2−G1 -0.026286).
- Did memory help? **NOT_TESTABLE** (inactive).
- Did collaboration help? **NOT_TESTABLE** (inactive).
- Did an external party reproduce any finding? **No** — BLOCKED.
- What failed? The source patch's sealed generalization, the successor, memory, collective and the efficiency claim.
- What remains inconclusive? H4/H5/H8/H11/H13 and the replication.
- What remains blocked? External reproduction, third-party audit, production MCPGate, PBFT.
- Do all four public surfaces agree? **Yes** — one canonical snapshot and manifest, verified live.

## What E165 establishes
1. A source-level change can move the development metric substantially (+0.04 to +0.23) and still **hurt** sealed performance.
2. Diagnosing on six development problems is not enough; the diagnosis itself overfits.
3. The 2×-budget control is the strongest baseline; a source change that loses to it is not an improvement.
4. Memory and collective arms collapsed to one source; no advantage is claimed.
5. The generalization harness (three domains × four representations, equivalent paraphrases) is the durable contribution.
6. Independent recomputation and governance held; external reproduction did not happen.

## What E166 should do
1. Use a **held-out diagnosis split** and a larger development set; the current diagnosis overfits.
2. Require a source patch to beat the 2×-budget control before it is even a candidate.
3. Add a **natural-language document** interface; none of the four representations uses free text.
4. Test whether a patch that helps one domain can be *blocked* from being applied to another (negative transfer gating).
5. Obtain an external reviewer before any further self-improvement claim.
