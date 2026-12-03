# E459-M Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**NONSTATIONARY_GOVERNED_ROUTING_SUPPORTED** (preregistered; H1–H6 SUPPORTED, H7 external review BLOCKED).

- Static loses **44.3** and **42.3** post-change solves to the oracle.
- CUSUM: **242.1** / **240.0**, detection **47/48** and **40/48** within 48 attempts.
- Beats static by **27.0** / **23.4** and sliding by **15.2** / **10.3**.
- Stationary false alarms: mean **0.96** / **1.21**, max **5** / **6**.
- Memory: 576 signed attempts per salt; policy replays exactly; chain, tenant, replay, tamper all pass.

## Hypotheses

- **H1_regime_change_hurts**: SUPPORTED
- **H2_detect_and_recover**: SUPPORTED
- **H3_false_alarms_bounded**: SUPPORTED
- **H4_beats_baselines**: SUPPORTED
- **H5_memory_required**: SUPPORTED
- **H6_governance**: SUPPORTED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e459m-nonstationary-routing-2026-11-28/>
- Auditor: `verify_e459m_offline.py` (re-derives every world and every policy from the revealed salts)
- Generated: 2026-11-28T13:58:24Z

## Limits

- Constructed four-family competence world with a declared matrix, not LLM agents.
- Successes are deterministic draws from the committed salt; the change is designed and hidden from every arm.
- The oracle knows the post-change matrix and is an upper bound, not an achievable policy.
- CUSUM parameters were fixed before the run; other detectors and thresholds are not tested.
- False alarms are counted on stationary control worlds with the same policy.
- Two salts on one host; external reviewer NOT OBTAINED; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
