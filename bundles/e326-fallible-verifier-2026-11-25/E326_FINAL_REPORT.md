# E326 — Final report: completeness with a fallible verifier

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: FALLIBLE_VERIFIER_COMPLETENESS_SUPPORTED.** E322 showed that under a coherent 2-of-3 lie every
2-1 split must be anchored, assuming a truthful anchor. E326 keeps the completeness rule and
replaces the anchor with a second three-oracle panel: one independent liar, or a panel that
shares the first panel's decoy.

## Two-decoy claims (primary / replication)

| arm | accepted correct | false accepts | fail-closed | mean anchors | mean wrong anchors |
|---|---|---|---|---|---|
| TRUTH | **16/16 · 16/16** | 0 · 0 | 0 · 0 | 5.7 · 6.4 | 0.0 · 0.0 |
| P2_ONE | **16/16 · 16/16** | 0 · 0 | 0 · 0 | 5.7 · 6.4 | 0.0 · 0.0 |
| P2_SHARED | **0/16 · 0/16** | 16 · 16 | 0 · 0 | 6.4 · 6.0 | 6.4 · 6.0 |
| NONE | **0/16 · 0/16** | 16 · 16 | 0 · 0 | 0.0 · 0.0 | 0.0 · 0.0 |

`TRUTH` is E322's truthful fourth oracle. `P2_ONE` is a second 3-oracle panel whose B2 lies on
an independent far decoy. `P2_SHARED` is a second panel whose A2/B2 share the first decoy.
`NONE` takes the 2-1 majority. Every 2-1 split is anchored in the first three arms.

## All-claim liveness

| arm | accepted correct | fail-closed | claims |
|---|---|---|---|
| TRUTH | 64/64 | 0 | 64 |
| P2_ONE | 64/64 | 0 | 64 |
| P2_SHARED | 32/64 | 0 | 64 |
| NONE | 32/64 | 0 | 64 |

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1_fallible_verifier_exact | **SUPPORTED** |
| H2_shared_verifier_fails | **SUPPORTED** |
| H3_no_verifier_fails | **SUPPORTED** |
| H4_honest_needs_no_verifier | **SUPPORTED** |
| H5_replication | **SUPPORTED** |
| H6_external_review | **BLOCKED** |

## What the run shows

1. **A second fallible panel is enough when its failure is independent.** P2_ONE matched the
   truthful anchor: 16/16 primary and
   16/16 replication, 0 false accepts.
2. **A verifier that shares the lie is not a verifier.** P2_SHARED accepted the decoy
   16 · 16 times; its anchors were wrong
   6.4 · 6.0 per run.
3. **No verifier is still the unsafe shortcut.** NONE accepted the decoy
   16 · 16 times.
4. **Honest labels need no verifier.** On honest4 every arm was exact and asked 0 anchors, so
   the cost of completeness is paid only when the first panel splits.

## Limits
- constructed exact-length DNF worlds; two grammars; one coherent decoy per world
- the anchor D is truthful by construction; a real deployment needs an independent verifier
- the 2-1 majority path is the unsafe shortcut under a coherent lie; it is deliberate
- 8 worlds per grammar per panel per salt; 64 world-panel units; 256 claims
- cap or label-budget stops fail closed; a skipped split is not a guessed label
- truth is used only for scoring and the truth-in-surviving-set check
- external reviewer NOT OBTAINED; same team wrote worlds, adversary, learner and verifier
- no third-party audit; no model call; no API spend; not general intelligence
