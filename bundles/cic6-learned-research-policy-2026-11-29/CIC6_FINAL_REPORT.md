# CIC-6 — the research loop replaced by a learned policy

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · **Verdict: `LEARNED_RESEARCH_POLICY_SUPPORTED`** · **5/5 gates** · third order: **NOT_DEMONSTRATED**

| arm | accuracy salt 1 | accuracy salt 2 | fits / task | false promotions |
|---|---|---|---|---|
<tr><td>P0</td><td>1.00000</td><td>1.00000</td><td>4.00</td><td>0</td></tr><tr><td>k1</td><td>0.99963</td><td>0.99241</td><td>1.00</td><td>0</td></tr><tr><td>k3</td><td>0.99963</td><td>0.99241</td><td>1.00</td><td>0</td></tr>

## What this establishes
A policy learned from **signed development outcomes** picks the mechanism directly from four structural probes.
It reaches 0.99963 / 0.99241 against exhaustive 1.00000 /
1.00000 while spending **1.0** fit per task instead of 4.0 — a 4× reduction in research cost at a
≤0.8-point accuracy cost. The policy is registered as `PROCESS_RESEARCH`, and a fresh process reproduces it
exactly on salt 2.

## What it does not establish
- The k=1 and k=3 learners are identical on both salts: **no policy-learner improvement** (third order again
  NOT_DEMONSTRATED).
- The policy is a lookup over a declared probe set, not a learned program.
- Constructed families, one host, no external reviewer.

## Hypotheses
- **Q1_POLICY_MATCHES_SEARCH**: `True`
- **Q2_POLICY_IS_CHEAPER**: `True`
- **Q3_NO_FALSE_PROMOTION**: `True`
- **Q4_POLICY_INHERITED**: `True`
- **Q5_GOVERNANCE**: `True`
- **Q6_POLICY_LEARNER_IMPROVEMENT**: `False`
- **Q7_EXTERNAL_REVIEW**: `BLOCKED`

## Where this leaves Level 2
Level 2 has now been improved twice: CIC-1/2 removed redundant fits with an ordered process (~2.9 vs 4.0), and
CIC-6 removes the loop entirely (1.0 vs 4.0) with a preregistered accuracy band. Level 2 is a **cost**
result, robust across three independent salts. Level 3 remains the open problem in every line of work.

