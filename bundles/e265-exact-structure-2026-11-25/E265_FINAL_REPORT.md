# E265-X — Final report: exact structure recovery at scale

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Namespace:** E265-X is the parallel exact-structure study. The concurrent E265 (beam grammar) is a separate bundle; the frozen preregistration in this bundle retains the E265 label because renaming it after the freeze would break its hash. See `E265X_DESIGNATION.json`.

**Preregistered verdict: NOT_SUPPORTED.** The capability hypotheses passed; the
preregistered mechanism hypothesis (H5) did not, so the overall verdict stays
**NOT_SUPPORTED**. This is published with the positive rows intact.

## Headline

Consistency-first **exact cover** recovered the exact DNF rule on
**47/48** primary sealed worlds (4 terms x 3 literals, 12
features) and **47/48** secondary sealed worlds (4 terms x 4
literals). Accuracy-greedy over the same grammar solved
**40/48** and **39/48**.
The two-feature table solved **0/48** and **0/48**.

On the independent replication salt, exact cover solved
**48/48** and **42/48**.

McNemar on the primary set: 8 worlds
only exact-cover, 1 only accuracy-greedy,
one-sided p = 0.0195.
Mean test accuracy difference +0.0082
(95% CI 0.0017 ..
0.0156).

## The E264 forensic finding

E264 declared a "3-literal, 3-term" sealed grammar but its generator reused
features across terms, silently collapsing terms to 1-2 literals. Recomputed
from E264's revealed salt: **39/72 terms collapsed**
in **23/24 worlds**. E264's 5/24 exact result therefore
did not test the intended 3x3 structure. E265 uses exact-length terms and finds
that the intended structure is recoverable at 47/48 and 47/48.

## Why the verdict is NOT_SUPPORTED

H5 was preregistered as the mechanism claim: consistency filtering alone should
beat accuracy-greedy. It did not reach significance
(3 vs
0,
p = 0.125).
Consistent-greedy reached 43/48. The gain therefore
comes from the combination of consistency, exact cover and held-out ranking, not
from filtering alone. This attribution is exploratory; it was not the
preregistered rule.

## Hypotheses
| Hypothesis | Verdict |
|---|---|
| H1_primary_exact | **SUPPORTED** |
| H2_beats_accuracy_greedy | **SUPPORTED** |
| H3_secondary_exact | **SUPPORTED** |
| H4_replication | **SUPPORTED** |
| H5_consistency_mechanism | **NOT_SUPPORTED** |
| H6_e264_forensic | **SUPPORTED** |
| H7_checkpoint_resume | **SUPPORTED** |
| H8_external_review | **BLOCKED** |

## Limits
- constructed noise-free DNF; the inductive bias (an exact consistent rule exists) is true by construction
- development exposes only 8 features / 2-literal terms; sealed uses 12 features / 3-4 literal terms
- 48 sealed worlds per set per salt; 192 sealed worlds total
- external reviewer NOT OBTAINED; same team wrote worlds, arms and verifier
- no third-party audit; no model call; no API spend
