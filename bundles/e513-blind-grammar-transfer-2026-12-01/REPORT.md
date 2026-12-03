# BLIND-GRAMMAR-1 — transferring a learned discovery policy across blinded generators

Verdict: `NOT_SUPPORTED` (2/5) · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · 0 model calls.

## What was asked
Can a discovery method learned on one hidden mechanism generator be transferred to a second, independently generated one?

## Measured capability (mean over 96 test campaigns, per salt)

- BIASED: FROZEN 6.000, RANDOM 2.783, MEMORY 6.000
- UNBIASED: FROZEN 3.375, RANDOM 2.833, MEMORY 5.692 (salt beta reproduces)

## Why the preregistered verdict is NOT_SUPPORTED
H2 and H5 failed and H6 could not hold. Two causes are design defects in this study, not in the phenomenon: the BIASED generator's optimum is the identity order (so the fixed arm is already at the ceiling), and H2 assumed only a structural prior could transfer.

## Exploratory result (labelled, not gated)
MEMORY − FROZEN in UNBIASED = 2.317 / 2.208; MEMORY − RANDOM = 2.858 / 2.708. The policy selected on the development batch (GREEDY2) transferred to fresh generator instances and beat both the fixed order and random search where the fixed order fails. In BIASED it matched the ceiling (difference 0.000), i.e. transfer did not hurt.

## Limits
- constructed microcosm: one chain prerequisite per mechanism, gain 1.0 or 0.2
- the policy library is operator-declared; MEMORY selects, it does not synthesise a policy
- two blinded generators from one family, not two scientific domains
- probe responses are Bernoulli(realised gain); no cost beyond the probe count
- one host; two salts; no external reviewer; no independent reproduction
