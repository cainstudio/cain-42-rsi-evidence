# DST Limitations

- Constructed selection microcosm: a run is a 40-trial Bernoulli sample, not a model call; the study measures the price of a vote, not the research procedures.
- Every honest draw and the unselected attacker run come from the committed salt; the selected distinct run is modelled at the exact conditional mean E[X | X >= bar], so DISTINCT is an analytic price, not a fresh Monte Carlo of the tail.
- The bar is 25 of 40 (the declared truth 0.62 rounded up); other bars change the price and are not swept.
- Duplicate ids are modelled by one run id under COMPLETE and by distinct declared ids under OPEN; a real system must bind the id to an execution receipt and store the full run log.
- Roots and run ids are declared and pinned out of band; an adversary that can forge a receipt defeats the rule.
- Forty worlds per salt, two salts, one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

- SELECT uses the exact conditional mean of the tail, not a fresh sample of the top W of M; the
  realised mean of the top W is slightly higher, so the measured price is conservative.
- The bar (25 of 40) is one declared evidence threshold; other bars change both the hit rate and the
  conditional mean and are not swept.
- OPEN models declared ids that are not bound to a run; a real deployment must bind the id to an
  execution receipt and store the full run log, which is the defence the study measures.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
