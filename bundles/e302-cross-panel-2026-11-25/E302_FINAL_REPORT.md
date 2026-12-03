# E302 — Final report: cross-panel exactness

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: CROSS_PANEL_EXACTNESS_SUPPORTED.** E299 answered a coherent 2-of-3 lie with one perfectly
truthful anchor. E302 removes the trusted oracle: a second 3-oracle panel, allowed one Byzantine
oracle, resolves disputed rows. It also removes E299's fail-closed confound: the budget is one label
per row and an empty cover is terminal.

## What was measured

- **Benign labels:** PIN 96/96 and DUAL
  96/96 accepted-correct, **0**
  and **0** false accepts. No benign fail-closed runs.
- **Incoherent 2-of-3 collusion:** PIN recorded **15**
  false accepts in 24. DUAL (P2 with one independent liar) was
  **24/24 exact with 0 false accepts**.
- **Coherent 2-of-3 lie:** PIN accepted the wrong rule on **23/24**.
  DUAL was **24/24 exact with 0
  false accepts**. A second fallible panel replaced the trusted anchor.
- **Correlated panels (limit):** when P2 repeats P1's two lie sources, DUAL accepted the wrong rule on
  **23/24**. Independence is necessary.
- **A second panel with two colluders (limit):** when P2 has two colluders on an independent set, DUAL
  still recorded **20** false accepts in 24; a second panel is not a
  guarantee when its own majority is corrupted.
- **Efficiency:** honest labels: PIN 34.8, DUAL 34.8, FULL
  384.0. P2 is never asked when P1 is unanimous.

## Primary: accepted-correct / claims (false accepts)

| P1 panel | PIN | DUAL | ANCHOR | FULL |
|---|---|---|---|---|
| honest | 24/24 (0 FA) | 24/24 (0 FA) | 24/24 (0 FA) | 21/24 (0 FA) |
| one_random | 24/24 (0 FA) | 24/24 (0 FA) | 24/24 (0 FA) | 21/24 (0 FA) |
| one_targeted | 24/24 (0 FA) | 24/24 (0 FA) | 24/24 (0 FA) | 21/24 (0 FA) |
| two_colluding | 0/24 (15 FA) | 24/24 (0 FA) | 24/24 (0 FA) | 0/24 (0 FA) |
| two_coherent | 0/24 (23 FA) | 24/24 (0 FA) | 24/24 (0 FA) | 0/24 (21 FA) |
| two_disjoint | 24/24 (0 FA) | 24/24 (0 FA) | 24/24 (0 FA) | 21/24 (0 FA) |

## Stress: DUAL under P2 correlation and independent collusion

| P1 panel | P2 kind | accepted-correct | false accepts | claims |
|---|---|---|---|---|
| two_colluding | one | 24 | 0 | 24 |
| two_colluding | shared | 0 | 15 | 24 |
| two_colluding | two | 4 | 20 | 24 |
| two_colluding | same | 0 | 15 | 24 |
| two_coherent | one | 24 | 0 | 24 |
| two_coherent | shared | 0 | 23 | 24 |
| two_coherent | two | 2 | 21 | 24 |
| two_coherent | same | 0 | 23 | 24 |

## Why a second panel works — and when it does not

A unanimous P1 row is truthful in every regime here (at most two of three oracles lie), so DUAL uses it
as-is. On a 2-1 row DUAL asks P2. If P2 contains at most one Byzantine oracle, its 2-of-3 majority is
truthful and the row is resolved correctly. The learner then sees truthful labels and pins the exact rule.

Two failures follow directly. If P2 repeats P1's lie sources, both panels say the same wrong thing and
no cross-check exists; that is the correlated-panel limit. If P2 itself has two colluders on an
independent set, its majority is wrong on that set, injecting false labels; the cross-check is only as
good as the second panel's quorum.

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_benign_liveness | **SUPPORTED** |
| H2_incoherent_collusion | **SUPPORTED** |
| H3_coherent_lie_second_panel | **SUPPORTED** |
| H4_correlated_panels_limit | **LIMIT_CONFIRMED** |
| H5_independently_colluding_panel_limit | **LIMIT_CONFIRMED** |
| H6_efficiency | **SUPPORTED** |
| H7_replication | **SUPPORTED** |
| H8_checkpoint_resume | **SUPPORTED** |
| H9_external_review | **BLOCKED** |

## Limits

- constructed DNF worlds; two grammars (8/3/3 and 9/4/3); 12 worlds per grammar per salt
- 288 primary claims and 384 stress claims; 1,536 arm decisions
- P2 is assumed to have at most one Byzantine oracle for H2/H3; H4/H5 test violations of that assumption
- liars are hash-selected, boundary-targeted or a different DNF rule; not an optimal adversary
- the anchor arm is a reference with a truthful oracle by construction, not a deployment claim
- sound enumeration can cap; an empty cover is terminal and is counted as fail-closed, never as correct
- truth is used only for scoring; the learner never sees it
- external reviewer NOT OBTAINED; same team wrote worlds, panels, learner, policies and verifier
- no third-party audit; no model calls; no API spend; one host; not general intelligence
