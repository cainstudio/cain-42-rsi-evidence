# KSR-77 limitations

- **Meta-learning not established.** CHAIN vs META_NO_LEARN = +0.0115
  (95% CI -0.0026 to +0.0256). The feature architecture and inheritance do the
  work; weight learning over the initial policy is not significant.
- **No transfer over the best fixed-order control** (CHEAPEST):
  +0.0294, CI crosses zero, just under SESOI 0.03.
- **No oracle superiority.** CHAIN 0.5806 vs MOST_DEMAND 0.5675 (tie).
- **No monotonic compounding.** Learning-curve slope +0.0008/gen, CI includes 0.
- **Third-order NULL; multilineage NOT_TESTED.**
- **Controlled simulator.** No empirical-learning claim; primitives are
  curriculum-specific and the agent is not a general problem solver.
- **Parameterised policy**, not open-ended program synthesis.
- **Pilot-selected hyperparameters**; confirmatory seeds are disjoint, but the
  method family was chosen during calibration. This is disclosed.
- **External reproduction is 0.**
- No AGI, established RSI, Level E, exponential-growth or unlimited-improvement
  claim.
