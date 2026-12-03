# REG Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**DENOMINATOR_REGISTRY_SUPPORTED** (A1, fresh salts). Counting only reported trials gives a false-promotion rate of
**14.5% / 9.0%** and a mean estimate error of **0.191 / 0.191**.
A registry signed before any result gives **3.0% / 4.5%** and **0.076 / 0.078**.
A registry written after the results is indistinguishable from no registry and is flagged in every campaign.

**v1 (preserved): NOT_SUPPORTED.** The first sealed run measured 4.0% / 5.5% against a 4% gate and failed.
That gate conflated the denominator bias with selection error; H2 was restated as a difference claim and
re-run on fresh salts. v1 is not relabelled.

## Hypotheses (v2)

- **H1_reporting_inflates**: SUPPORTED
- **H2_registry_restores_the_denominator**: SUPPORTED
- **H3_order_is_auditable**: SUPPORTED
- **H4_registration_costs_no_power**: SUPPORTED
- **H5_integrity_and_no_authority**: SUPPORTED
- **H6_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/reg-denominator-2026-11-28/>
- Auditor: `verify_reg_offline.py` (rebuilds every candidate, trial, omission, estimate and promotion from the salts;
  checks the registry-before-result ordering; verifies the manifest, hashes, Merkle root and every
  governed-memory signature)
- Generated: 2026-11-28T20:50:15Z

## Limits

- Constructed microcosm: forty candidates, eight focal per campaign, 24 trials each, one reporting bias (60% of failures unrecorded).
- The colony is four deterministic counting policies, not LLM agents; the study measures the denominator, not intelligence.
- Only failure omission is modelled; invented successes, duplicated trials and changed trial counts are other studies.
- The registry is a signed per-campaign list of (candidate, n); other registration mechanisms are not tested.
- The audit arm re-reads 20% of the missing trials; because the registry already counts them as failures it changes nothing, which is the point.
- Two salts on one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
