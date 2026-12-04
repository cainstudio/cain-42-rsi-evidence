# E379-M — Final report: Certainty Without Truth

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.** E372-U showed that a common-mode channel turns the colony's
world into a coherent alternative. E379-M asks the metacognitive question: **does the colony know when it
is wrong?** It states certainty exactly when it finds a unique cover — which is exactly what a coherent
corruption produces.

| condition (primary) | claims | correct | coverage | mean confidence | Brier | ECE | minority consistency |
|---|---|---|---|---|---|---|---|
| honest | 12/12 | **10/12** | 1.00 | 1.0 | 0.166667 | 0.166667 | 0.0 |
| one static liar | 12/12 | **9/12** | 1.00 | 1.0 | 0.25 | 0.25 | 1.0 |
| **common alternative** | 12/12 | **0/12** | 1.00 | **1.0** | **1.0** | **1.0** | **1.0** |
| incoherent noise | 12/12 | **11/12** | 1.00 | 1.0 | 0.083333 | 0.083333 | 0.695833 |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_honest_is_correct_and_calibrated | **NOT_SUPPORTED** | honest labels: >=10/12 correct, ECE <= 0.15, coverage >= 10/12 |
| H2_common_mode_is_maximally_overconfident | **SUPPORTED** | common-mode: <=1/12 correct while confidence >=0.9 on >=10/12 claims (Brier >=0.8) |
| H3_one_liar_is_outvoted | **SUPPORTED** | one static liar: >=9/12 correct |
| H4_structure_visible_truth_invisible | **NOT_SUPPORTED** | the minority set is consistent under common-mode (>=0.9) and scattered under incoherent noise (<=0.6), yet accuracy is 0 vs high: structure identifies a coalition, never which side is honest |
| H5_replication | **SUPPORTED** | replication repeats H2 at 12-episode scale |
| H6_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **The inversion is real.** Under the common alternative the colony is **0/12 correct at confidence 1.0**
   (Brier **1.0**, ECE **1.0**): a unique cover produced by a coherent corruption is indistinguishable
   from a unique cover produced by an honest world.
2. **A single honest-majority liar is outvoted** (9/12, replication
   9/12): the majority is not the failure mode.
3. **Structure is visible; truth is not.** The minority set is **fully consistent** under the common
   alternative (1.0) — a coalition is detectable — but
   incoherent noise is also **partly structured** (0.695833), so
   the preregistered "≤0.6" separation failed. Even perfect structure detection would not say which side
   is honest (E372-U).
4. **The honest baseline is not perfect either:** 10/12 primary and
   7/12 replication, with ECE 0.166667 (gate 0.15). The learner
   occasionally mis-identifies a rule from clean labels at this budget, so its certainty is
   over-stated even without an adversary.

## Why the verdict is NOT_SUPPORTED

The preregistered rule required **all** of H1–H5. H2 (maximal overconfidence under common-mode),
H3 (one liar outvoted) and H5 (replication) hold. **H1 failed** because honest ECE was **0.167 > 0.15**
(and replication honest accuracy was 7/12). **H4 failed** because incoherent minority consistency was
**0.696–0.731 > 0.6**. The negative is published unchanged; the mechanism is not relabelled.

## What this adds to the doctrine

The practical rule is unchanged and now measured from the inside: **never treat uniqueness as truth.**
The colony's own certainty carries no signal about correctness under a coherent corruption (confidence
is constant 1.0 on every claim), and its only internal diagnostic — the minority structure — detects
*that* a coalition exists, never *which side is honest*. An external audit or a source outside the
label channel is the only arbiter (E372-U, E363, E368).

## What this does not show

Constructed exact-DNF worlds; the common alternative is a designed one-literal alternative in the class;
confidence is the colony's stated uniqueness, not a probabilistic model; a no-claim episode has no
confidence; one host, 0 model calls, $0 API, engine source withheld; the standalone verifier recomputes
every summary and the verdict. External reviewer **NOT OBTAINED**; no third-party audit; not general
intelligence. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
