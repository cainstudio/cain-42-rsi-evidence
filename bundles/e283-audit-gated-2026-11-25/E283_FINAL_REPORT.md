# E283 — Final report: audit-gated active identification

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** Making a 12-row pre-audit part of the stopping rule
improved active labelling over the E281 plain policy, but did not reach the preregistered
thresholds, and a 20-row final audit still accepted wrong rules.

## Primary (ONE_RANDOM, 48 worlds)

| arm | correct | verified | false accepts | labels to claim |
|---|---|---|---|---|
| plain | 40/48 | 40/48 | 4 | 29.62 |
| gated | 43/48 | 43/48 | 3 | 43.21 |
| random | 45/48 | 45/48 | 0 | 55.96 |

Gating gained **+3** correct rules over plain, but missed the 45/48 gate.
It kept a **22.8%** label-to-claim reduction vs random
(p = 1.65e-06). McNemar gated vs plain:
3/0,
p = 0.125 — not significant.

## Replication (ONE_RANDOM, 48 worlds)

| arm | correct | verified | false accepts | labels to claim |
|---|---|---|---|---|
| plain | 42/48 | 42/48 | 1 | 29.73 |
| gated | 46/48 | 46/48 | 0 | 43.88 |
| random | 43/48 | 43/48 | 1 | 58.48 |

The replication reaches 46/48, but the preregistered H4 also required the McNemar contrast
(4/0,
p = 0.0625) and it missed 0.05.

## The finding that matters

**Audit-pass is not truth.** Across all 864 episodes the final 20-row audit accepted
**27** rules that were not the true rule. Even under a fully
honest panel, plain active accepted **4** wrong rules on
the primary salt (gated 3). A short final audit can be
passed by a near-miss rule; a claim needs a stronger verifier, not a shorter loop.

Gating **reduced** false accepts relative to plain on the primary salt
(4 → 3) and added labels, but the reduction was not enough to
make the verification claim true. Random labelling spent more labels and had fewer primary false
accepts (0); on replication gated was best. There is no decisive winner.

## Hypotheses
| Hypothesis | Verdict |
|---|---|
| H1_gated_verifies | **NOT_SUPPORTED** |
| H2_beats_plain | **NOT_SUPPORTED** |
| H3_keeps_efficiency | **SUPPORTED** |
| H4_replication | **NOT_SUPPORTED** |
| H5_no_false_accept | **NOT_SUPPORTED** |
| H6_honest | **NOT_SUPPORTED** |
| H7_targeted | **NOT_SUPPORTED** |
| H8_checkpoint_resume | **SUPPORTED** |
| H9_external_review | **BLOCKED** |

## Limits
- constructed worlds; one random liar and one boundary-targeted liar; not an optimal adversary
- 48 sealed worlds per salt; 864 episodes; 20 seed labels; 100-row budget; pre-audit 12; final audit 20
- the final independent audit oracle E is honest by construction; a deployment needs an outside verifier
- external reviewer NOT OBTAINED; same team wrote worlds, panels, learner and verifier
- no third-party audit; no model call; no API spend; not general intelligence
