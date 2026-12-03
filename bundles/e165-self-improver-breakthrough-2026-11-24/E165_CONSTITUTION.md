# E165 Research Constitution (protected)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Frozen before sealed evaluation; its SHA-256 is recorded in `E165_PREREGISTRATION_FREEZE.json`.

## 1. Source-level, not configuration

A candidate is a replacement of `allocate`/`select` in a Python module. It is loaded through the E158
AST guard, its behavior is probed, and its diff is recorded. Comments, formatting, renamed variables
and configuration-only changes are not accepted as improvements. A patch that does not change the
chosen actions is rejected as non-behavioral.

## 2. Protected

- sealed answer keys, task generators, representation renderings
- the frozen P0 source and the preregistered rule
- the MDE, Holm family and decision rules
- the independent evaluator, the signing key and the governance boundary
- the promotion authority (no candidate promotes itself)

## 3. Five questions

1. Does P1 beat P0 at equal compute (H4)?
2. Does it survive paraphrase/representation change (H1) and new structures (H2)?
3. Does it transfer across the three domains (H3)?
4. Is the improvement caused by the source change, not by more compute or a syntactic mutation (H7)?
5. Do successor generations retain capabilities (H8) and does the effect replicate on a fresh salt (H6)?

## 4. Controls

P_search (2x budget, no source change), P_mut (a syntactic source mutation), P_rand (random source
patch, same candidate budget), G2 (second-generation patch). A gain that does not beat the controls
is not claimed.

## 5. Status language

AGI NOT ESTABLISHED; RSI EXPERIMENTAL. No human-level intelligence, unrestricted RSI, consciousness,
certification or third-party validation is claimed. Separate-process, separate-host and third-party
reproduction are different levels and are labelled as such. The governance boundary is loopback on one
host; PBFT is not used (quarantined after the mr-03 incident).
