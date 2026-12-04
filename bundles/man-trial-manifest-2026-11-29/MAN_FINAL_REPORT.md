# MAN Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**NOT_SUPPORTED** (preregistered). A full manifest gives false promotion **2.0% / 3.5%**
and error **0.076 / 0.080**. Half coverage with all candidates competing gives
**19.0% / 20.0%**; gating to manifested candidates gives
**5.5% / 4.0%** at a cost of **19.0 / 16.0** points of correct promotion.
A forged manifest declares on **62.0% / 67.0%** and is flagged in every campaign.

**H3 is NOT_SUPPORTED:** gating was required to be at least 1 point worse than full coverage and measured
+3.5 and +0.5 points, missing by 0.5 on salt 2. The negative is published unchanged.

## Hypotheses

- **H1_manifest_restores_the_denominator**: SUPPORTED
- **H2_partial_compliance_does_not_degrade_gracefully**: SUPPORTED
- **H3_gating_helps_but_is_not_coverage**: NOT_SUPPORTED
- **H4_gating_costs_capability**: SUPPORTED
- **H5_a_forged_manifest_is_flagged**: SUPPORTED
- **H6_integrity_and_no_authority**: SUPPORTED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/man-trial-manifest-2026-11-29/>
- Auditor: `verify_man_offline.py` (rebuilds every candidate, trial, omission, manifest, eligibility set, estimate and
  promotion from the salts; checks manifest-before-result ordering; verifies every memory signature)
- Generated: 2026-11-28T21:13:10Z

## Limits

- Constructed microcosm: forty candidates, eight focal per campaign, 24 trials each, 60% of failures omitted.
- The colony is seven deterministic counting policies, not LLM agents; the study measures the denominator, not intelligence.
- Manifest coverage is assigned by the salt per candidate; a real organisation's compliance is not modelled.
- A manifest declares only n, not the trial inputs; a fabricated n with a fabricated manifest ordering is caught only by the ordering audit.
- Only failure omission is modelled; invented successes and duplicated trials are not.
- Two salts on one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
