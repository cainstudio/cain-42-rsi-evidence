# E186 — When does self-improvement compound?

FIRME AI CORPORATION · CAIN-42 is an AGI–RSI research organism. · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict: CONDITIONAL_COMPOUNDING_SUPPORTED** (preregistered)

Promotion used development tasks only. 64 random domains per salt, 30 sealed tasks per domain; the domain is the unit of inference.

## Salt main

Sealed solve rate G0..G5: 0.211 → 0.405 → 0.602 → 0.802 → 1.000 → 1.000
- step 1: +0.193 (95% CI +0.186..+0.200, p 5.1e-56), Holm 1e-55 → SUPPORTED
- step 2: +0.197 (95% CI +0.193..+0.201, p 3.6e-70), Holm 1.1e-69 → SUPPORTED
- step 3: +0.201 (95% CI +0.199..+0.202, p 4.5e-93), Holm 2.2e-92 → SUPPORTED
- step 4: +0.198 (95% CI +0.195..+0.201, p 1.5e-76), Holm 5.8e-76 → SUPPORTED
- step 5: +0.000 (95% CI +0.000..+0.000, p 1), Holm 1 → NOT SUPPORTED
- final vs random-macro library: +0.785 (95% CI +0.779..+0.792, p 1e-95)
- final vs equal-total-compute frozen search: +0.732 (95% CI +0.718..+0.745, p 7.8e-74)
- gain when 0/6 concepts are replaced: +0.789 (95% CI +0.783..+0.794, p 9.2e-99)
- gain when 1/6 concepts are replaced: +0.343 (95% CI +0.299..+0.386, p 9.1e-24)
- gain when 3/6 concepts are replaced: +0.079 (95% CI +0.065..+0.094, p 1.9e-16)
- gain when 6/6 concepts are replaced: +0.001 (95% CI -0.000..+0.003, p 0.079)
- H1 SUPPORTED, H2 SUPPORTED, H3 SUPPORTED, H4 SUPPORTED, H5 SUPPORTED

## Salt rep

Sealed solve rate G0..G5: 0.221 → 0.413 → 0.607 → 0.805 → 1.000 → 1.000
- step 1: +0.192 (95% CI +0.183..+0.201, p 6.8e-49), Holm 1.4e-48 → SUPPORTED
- step 2: +0.194 (95% CI +0.188..+0.201, p 1.5e-56), Holm 4.4e-56 → SUPPORTED
- step 3: +0.198 (95% CI +0.194..+0.202, p 5.1e-74), Holm 2.5e-73 → SUPPORTED
- step 4: +0.195 (95% CI +0.189..+0.201, p 1.1e-60), Holm 4.4e-60 → SUPPORTED
- step 5: +0.000 (95% CI +0.000..+0.000, p 1), Holm 1 → NOT SUPPORTED
- final vs random-macro library: +0.778 (95% CI +0.769..+0.787, p 3.2e-86)
- final vs equal-total-compute frozen search: +0.739 (95% CI +0.726..+0.751, p 6.7e-77)
- gain when 0/6 concepts are replaced: +0.779 (95% CI +0.770..+0.788, p 1.7e-86)
- gain when 1/6 concepts are replaced: +0.336 (95% CI +0.293..+0.378, p 7.2e-24)
- gain when 3/6 concepts are replaced: +0.074 (95% CI +0.063..+0.085, p 9.6e-21)
- gain when 6/6 concepts are replaced: +0.001 (95% CI -0.000..+0.003, p 0.079)
- H1 SUPPORTED, H2 SUPPORTED, H3 SUPPORTED, H4 SUPPORTED, H5 SUPPORTED

## Limits

- H1–H3 were expected by construction: sealed programs are built from a concept hierarchy present in development tasks, and the smoke run before the freeze (3 throwaway domains) already reached the ceiling. This is a test of controls and conditions, not a new capability.
- A child's library contains its parent's, so losses between steps are nearly impossible structurally; the last step is bounded by the 30-task ceiling.
- Constructed integer-tuple domain; designed learner; no model; $0; one host; same team; external review NOT COMPLETED.
