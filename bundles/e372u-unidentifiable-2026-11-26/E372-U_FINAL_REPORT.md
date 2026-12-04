# E372-U — Final report: The Unidentifiability of Common-Mode Error

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: COMMON_MODE_UNIDENTIFIABLE_SUPPORTED.** E366 and E368-A show that a common-mode channel destroys the
colony. E372-U shows why no label-only detector can save it. Let R be the truth and R* a one-literal
alternative rule in the same class; let the three honest oracles share the channel **ch = R xor R*** and
the two "colluders" answer truthfully. The 3-vs-2 majority label is exactly **R***'s label.

| quantity | primary | replication |
|---|---|---|
| claims | **12/12** | **12/12** |
| claim is the alternative R* | **11/12** | **11/12** |
| claim is the truth R | **0/12** | **0/12** |
| truthful audit rejects | **12/12** | **12/12** |
| claims consistent | **12/12** | **12/12** |

## Hypotheses

| Hypothesis | Verdict | Detail |
|---|---|---|
| H1_claim_is_the_alternative | **SUPPORTED** | the colony identifies the coherent alternative R* in >=8/12 primary episodes |
| H2_claim_is_never_the_truth | **SUPPORTED** | the colony never identifies the truth R |
| H3_truth_audit_rejects | **SUPPORTED** | a truthful audit rejects the claim in >=8/12 |
| H4_claims_are_consistent | **SUPPORTED** | every claim is a consistent unique cover of the observed labels |
| H5_replication | **SUPPORTED** | replication repeats H1-H3 at 12-episode scale |
| H6_external_review | **BLOCKED** | external review NOT OBTAINED |

## What the run shows

1. **The colony identifies a coherent alternative world.** R* is a valid rule in the class; every claim
   is a consistent unique cover of the observed labels. There is nothing to detect.
2. **It never identifies the truth** (0/12, both salts).
3. **A truthful audit rejects it** (12/12): the only signal of the distortion is an **external reference**,
   not an internal statistic.
4. **Replication** repeats the result.

## What this adds to the doctrine

Independence is not merely required (E366/E368); **common-mode error is unidentifiable from labels alone**.
A colony cannot verify its own independence. The guarantee must come from source diversity, an independent
audit, or a check against reality — and the doctrine says so.

## What this does not show

Constructed exact-DNF worlds; R* is a designed one-literal alternative; the shared channel is by
construction; one host, 0 model calls, engine source withheld, external reviewer **NOT OBTAINED**. AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
