# E172 — Can CAIN-42 improve its own improvement process, starting from its own earlier process?

**Disclosure (headline):** the starting point (theta0) is the organism's own E165-era improvement process (diagnose and accept on 6 problems), which E166 showed is weaker; humans made that fix in E166. E172 asks whether the organism makes the leap itself, automatically, at the same research budget.

FIRME AI CORPORATION · CAIN-42 · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Frozen commit `f2a35f49b`; $0; no model calls; 40 meta-test campaigns; 40320 rows.

## What changed in the improvement process (chosen by the organism's own meta-search)

| Policy component | Original (theta0) | Self-selected (theta*) |
|---|---|---|
| eval_size | 2x1 | 6x2 |
| holdout_frac | 0.0 | 0.25 |
| accept_margin | 0.01 | 0.0 |
| scope | singles | pairs_first |
| compose | none | greedy |

Meta-development score (mean improvement produced vs P0): theta0 +0.0082 -> theta* +0.0778 over 4 rounds.

## Confirmatory results (fresh campaigns, never used in the search)

- **H1 (primary) — improvements produced by theta* vs theta0:** +0.0672 (95% CI +0.0614..+0.0731; campaign-clustered CI [0.058873, 0.07547]; n=1440; p=1.9e-96) → **SUPPORTED**
- **H2 — theta* vs a random policy:** +0.0552 (95% CI +0.0497..+0.0608; campaign-clustered CI [0.045161, 0.065666]; n=1440; p=3.5e-75) → **SUPPORTED**
- **H3 — held-out wording family C (non-inferiority):** +0.0000 (95% CI +0.0000..+0.0000; campaign-clustered CI [0.0, 0.0]; n=1440; p=1) → **PASS**
- **H4 — per-domain non-inferiority:** REPAIR +0.0589 (95% CI +0.0474..+0.0704; campaign-clustered CI [0.046776, 0.071181]; n=480; p=7.5e-22); MATH +0.0820 (95% CI +0.0737..+0.0903; campaign-clustered CI [0.072779, 0.091812]; n=480; p=4.7e-62); CAUSAL +0.0608 (95% CI +0.0506..+0.0710; campaign-clustered CI [0.049453, 0.072422]; n=480; p=4.3e-28) → **PASS**
- **H5 — fresh replication (clean archive, new salt):** +0.0773 (95% CI +0.0692..+0.0853; campaign-clustered CI [0.066901, 0.087183]; n=720; p=1.2e-64) → **SUPPORTED**
- Improvement produced vs P0: theta0 +0.0035 (95% CI -0.0002..+0.0072; campaign-clustered CI [-0.000132, 0.007319]; n=1440; p=0.032); theta_star +0.0707 (95% CI +0.0644..+0.0771; campaign-clustered CI [0.062715, 0.079401]; n=1440; p=1.8e-91); theta_random +0.0155 (95% CI +0.0117..+0.0194; campaign-clustered CI [0.007633, 0.025649]; n=1440; p=3.1e-15)
- Held-out acceptance rate: theta0 0.57, theta_star 0.97, theta_random 0.42

## What this does and does not show

- It tests second-order improvement directly: the thing being improved is the process that produces improvements, and the evidence is the quality of the improvements that process produces on problems it never saw.
- Every policy gets exactly 1,152 evaluation task-runs per episode; the organism chooses how to spend them. The search space is designed; the organism selects, it does not write new process code.
- Constructed tasks; one host; same team built tasks, process and evaluator; no external review. AGI NOT ESTABLISHED · RSI EXPERIMENTAL.
