# VBI Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**VALUE_OF_INFORMATION_GATE_SUPPORTED** (preregistered). Mean loss, salt 1 / salt 2: VOI **67.625 / 49.0**, NEVER **313.5 / 295.75**,
ALWAYS **163.75 / 180.125**, SEVERITY **108.875 / 109.625**, VOI_DECLARED **98.125 / 65.25**,
ORACLE **3.125 / 4.25**.

## Hypotheses

- **H1_voi_beats_never**: SUPPORTED
- **H2_voi_beats_verifying_everything**: SUPPORTED
- **H3_declared_severity_is_captured**: SUPPORTED
- **H4_voi_is_the_best_non_oracle_arm**: SUPPORTED
- **H5_integrity_and_declaration_record**: SUPPORTED
- **H6_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e474-vbi-value-of-information-2026-11-29/>
- Auditor: `verify_vbi_offline.py` (re-derives all 8 worlds × 7 arms from the salts, every budget spend, mean and hypothesis)
- Generated: 2026-11-28T22:21:29Z

## Limits

- Constructed 60-claim microcosm with deterministic draws from the salt.
- Verification is exact when bought; a noisy verifier is not modelled.
- One liar declares the maximum severity on ten benign, cheap claims.
- Loss is defect severity; verification cost is added in total_loss, not in the headline loss.
- Eight worlds per salt; the auditor re-derives every world, budget and policy.
- External reviewer NOT OBTAINED; not general RSI, not AGI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
