# E331 limitations

1. constructed exact-DNF worlds; two grammars; truthful oracles only (no liar)
2. two drift kinds (one literal, one term) and two fixed drift indices (20, 70); other timings and magnitudes are not tested
3. the drift is guaranteed to change at least 5% of rows; a drift whose effect is never observed on a queried row is undetectable and is not modelled
4. SUFFIX re-identifies only from the first row that cannot be a pre-drift label; post-drift rows asked before that row are discarded
5. the 24-row post-recovery audit is a guard, not a proof; perfect-vs-near-miss distinguishability is limited by observed rows (E283/E288/E306)
6. truth is used only for scoring; same team wrote worlds, policies and verifier
7. one host; 0 model calls; no API spend; not general intelligence
8. external reviewer NOT OBTAINED; no third-party audit

## Specific to this study

* The drift indices (20, 70) are fixed. A drift at another time changes the detection
  latency and the label cost; it is not tested.
* Only two drift kinds (one literal, one term) are tested. A drift that changes only rows
  never queried is undetectable; the admission rule (≥5% row difference) makes the change
  observable but does not guarantee it is observed quickly.
* `SUFFIX` is deliberately conservative: it discards every post-drift row asked before the
  first conflict row. That is sound but leaves efficiency on the table.
* The 24-row post-recovery audit cannot distinguish a near-miss rule from the truth if the
  differing rows are never observed. Zero wrong final claims is a measured result, not a
  proof for arbitrary drift.
* Constructed worlds; same team wrote the worlds, policies and verifier; one host.
* No external reviewer, no third-party audit, no AGI or unrestricted-RSI claim.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
