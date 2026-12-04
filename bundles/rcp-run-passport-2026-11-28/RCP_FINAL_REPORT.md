# RCP Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**RUN_PASSPORT_SUPPORTED** (preregistered). ID_ONLY captures **100% / 100%** at one root for one run.
UNBOUND captures **100% / 100%** at 32 roots for four runs. BOUND at 32 roots needs
**128** runs for the same **128** votes, and still captures at 128 roots
(**100% / 100%**, 512 runs).

## Hypotheses

- **H1_an_unbound_receipt_is_a_passport**: SUPPORTED
- **H2_the_passport_divides_the_price_by_roots**: SUPPORTED
- **H3_votes_scale_with_roots_only_unbound**: SUPPORTED
- **H4_honest_control**: SUPPORTED
- **H5_integrity_and_no_authority**: SUPPORTED
- **H6_limit_binding_prices_capture_it_does_not_prevent_it**: LIMIT_CONFIRMED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/rcp-run-passport-2026-11-28/>
- Auditor: `verify_rcp_offline.py` (re-derives every claim set, vote, run count, cost ratio and the verdict from the salts)
- Generated: 2026-11-28T21:53:06Z

## Limits

- Constructed selection microcosm: a run is a 40-trial Bernoulli sample, not a model call; the study measures receipt strength, not the research procedures.
- Every honest run and every selected lucky run is a deterministic draw from the committed salt.
- UNBOUND models a receipt that names the run and its result digest but not the root; BOUND adds root, host and process. A real receipt format must carry all of them.
- Re-homing is modelled by presenting the same run id under many roots; an auditor that dedupes only per root cannot see it.
- Forty worlds per salt, two salts, one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
