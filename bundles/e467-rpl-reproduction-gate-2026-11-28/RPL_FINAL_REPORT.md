# RPL Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**NOT_SUPPORTED** (preregistered). REPEAT and TRUST promote the same 21 / 23 candidates;
RECIPE, re-executing from the record, promotes 18 / 18 and refuses every
score that did not reproduce. COMPLETE keeps 0.625 / 0.6875 of true
improvements with 0 unreproduced promotions; AUDIT keeps 0.40625 / 0.34375
because half the records are incomplete.

## Hypotheses

- **H1_self_repetition_is_a_no_op**: SUPPORTED
- **H2_independent_rerun_rejects_unreproduced_promotions**: NOT_SUPPORTED
- **H3_complete_record_restores_proof_at_no_cost**: SUPPORTED
- **H4_refusing_an_incomplete_record_costs_power**: SUPPORTED
- **H5_false_promotions_and_reproduction**: SUPPORTED
- **H6_integrity_and_recipe_ordering**: SUPPORTED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e467-rpl-reproduction-gate-2026-11-28/>
- Auditor: `verify_rpl_offline.py` (re-derives the recipes, the hidden tie-breaks, every score, every arm decision,
  every aggregate, hypothesis and the verdict, and verifies the recipe-before-result ordering and every
  signed memory entry)
- Generated: 2026-11-28T20:11:29Z

## Limits

- Constructed microcosm: 64 candidates over 256 Bernoulli rows, deterministic draws from the committed salt, not a field study.
- The recipe's hidden parameter is a tie-break that selects which 64 rows are evaluated; real software has many such parameters, and only one is modelled.
- Self-repetition is modelled as reusing the same private tie; a different implementation is out of scope.
- The completeness policy (50% of recipes omit the tie) is designed; the audit is a syntactic field check, not proof of full reproducibility.
- Two salts on one host; the auditor re-derives every candidate, recipe and decision from the revealed salt.
- External reviewer NOT OBTAINED; not general RSI, not AGI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
