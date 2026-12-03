# OEC — open-ended composition: one salt compounded, one never tried

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: `NOT_SUPPORTED`** · external review NOT OBTAINED

| salt | FLAT | UNVERIFIED | COMPOSE | DEEP | BLOAT | ORACLE |
|---|---|---|---|---|---|---|
| 8f2bfb6e | 0.728 | 0.715 | 0.694 | 0.752 | 0.676 | 0.769 |
| cfa9a294 | 0.689 | 0.667 | 0.686 | 0.943 | 0.679 | 0.681 |

(Sealed depth-3 accuracy; higher is better.)

## Hypotheses
- **H1_composition_reaches_depth**: False
- **H2_verification_necessary**: True
- **H3_ancestor_necessary**: False
- **H4_open_ended_growth**: False
- **H5_size_is_not_mechanism**: False
- **H6_restart_reproduces**: True
- **H7_negative_transfer_refused**: True
- **H8_external_review**: BLOCKED

## What the experiment found
1. **Composition can reach a class a single tree cannot, but not reliably under this trigger.** On salt
   `cfa9a294` DEEP reached **0.943** against FLAT
   **0.689** (**+0.254**).
2. **On salt `8f2bfb6e` the capability was never attempted.** The composition trigger keyed on the
   best incumbent; a stump won the development holdout, so `candidate_for` returned nothing for three
   cycles. DEEP ended **0.752** against FLAT
   **0.728** (**+0.025**),
   below the preregistered +0.10 gate.
3. **Verification was necessary where composition was tried.** DEEP beat UNVERIFIED on both salts
   (H2 SUPPORTED): admitting a composition on training fit alone admitted mechanisms that did not hold.
4. **No ancestor test was possible.** X3 was never admitted, so H3 has no rows and is FAIL, not a pass.
5. **Negative transfer was refused** (H7): the deliberately refused composition was admitted 0 times.

## The measured bottleneck
The limiting mechanism is **opportunity gating, not composition**: a composition is generable only when
the current best mechanism is the one its parent can improve. When a cheap incumbent wins the sampled
development environment, the search never proposes the deeper mechanism, so a capability that exists is
never tested. The next experiment should decouple *proposal* from *incumbency* (propose compositions of
the top-k mechanisms, not only the top-1) and should be evaluated on a development stream that guarantees
XOR-structured environments.

## Cost and governance
2 salts, 6 arms, 3 cycles, 6 trials per cycle; deterministic; 0 model calls, $0 API. Every mechanism is a
learning procedure; no fitted parameter crosses from development to the sealed envs — each procedure is
re-fitted on 80 sealed samples and scored on 200 fresh labels.

## Verify it yourself
`python3 -I verify_oec_offline.py .`