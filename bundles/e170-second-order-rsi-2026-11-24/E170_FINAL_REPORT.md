# E170 — Can CAIN-42 improve its own improvement process?

FIRME AI CORPORATION · CAIN-42 · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Frozen commit `e15dbe9c4`; $0; no model calls; 40 meta-test campaigns; 40320 rows.

## What changed in the improvement process (chosen by the organism's own meta-search)

| Policy component | Original (theta0) | Self-selected (theta*) |
|---|---|---|

Meta-development score (mean improvement produced vs P0): theta0 +0.2455 -> theta* +0.2455 over 4 rounds.

## Confirmatory results (fresh campaigns, never used in the search)

- **H1 (primary) — improvements produced by theta* vs theta0:** +0.0000 (95% CI +0.0000..+0.0000; campaign-clustered CI [0.0, 0.0]; n=1440; p=1) → **NOT_TESTABLE_THETA_UNCHANGED**
- **H2 — theta* vs a random policy:** +0.1214 (95% CI +0.1117..+0.1311; campaign-clustered CI [0.095933, 0.147919]; n=1440; p=3.1e-112) → **NOT_TESTABLE_THETA_UNCHANGED**
- **H3 — held-out wording family C (non-inferiority):** +0.0000 (95% CI +0.0000..+0.0000; campaign-clustered CI [0.0, 0.0]; n=1440; p=1) → **PASS**
- **H4 — per-domain non-inferiority:** REPAIR +0.0000 (95% CI +0.0000..+0.0000; campaign-clustered CI [0.0, 0.0]; n=480; p=1); MATH +0.0000 (95% CI +0.0000..+0.0000; campaign-clustered CI [0.0, 0.0]; n=480; p=1); CAUSAL +0.0000 (95% CI +0.0000..+0.0000; campaign-clustered CI [0.0, 0.0]; n=480; p=1) → **PASS**
- **H5 — fresh replication (clean archive, new salt):** +0.0000 (95% CI +0.0000..+0.0000; campaign-clustered CI [0.0, 0.0]; n=720; p=1) → **NOT_TESTABLE_THETA_UNCHANGED**
- Improvement produced vs P0: theta0 +0.2352 (95% CI +0.2236..+0.2468; campaign-clustered CI [0.219079, 0.252516]; n=1440; p=4.1e-233); theta_star +0.2352 (95% CI +0.2236..+0.2468; campaign-clustered CI [0.219079, 0.252516]; n=1440; p=4.1e-233); theta_random +0.1138 (95% CI +0.1031..+0.1244; campaign-clustered CI [0.090003, 0.137217]; n=1440; p=2.9e-85)
- Held-out acceptance rate: theta0 1.00, theta_star 1.00, theta_random 0.75

## What this does and does not show

- It tests second-order improvement directly: the thing being improved is the process that produces improvements, and the evidence is the quality of the improvements that process produces on problems it never saw.
- The search is over a designed policy space of a human-built meta-researcher; the organism selects and combines policy components, it does not invent new process code.
- Constructed tasks; one host; same team built tasks, process and evaluator; no external review. AGI NOT ESTABLISHED · RSI EXPERIMENTAL.
