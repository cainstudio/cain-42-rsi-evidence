# RCP Limitations

- Constructed selection microcosm: a run is a 40-trial Bernoulli sample, not a model call; the study measures receipt strength, not the research procedures.
- Every honest run and every selected lucky run is a deterministic draw from the committed salt.
- UNBOUND models a receipt that names the run and its result digest but not the root; BOUND adds root, host and process. A real receipt format must carry all of them.
- Re-homing is modelled by presenting the same run id under many roots; an auditor that dedupes only per root cannot see it.
- Forty worlds per salt, two salts, one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

- UNBOUND assumes the auditor dedupes only per root; an auditor that dedupes the run id globally
  would see the re-homing. The study measures the receipt, not one particular auditor.
- The bound receipt's limit is real: 128 roots × 4 runs = 512 experiments is affordable for a
  determined operator, so binding prices capture rather than preventing it.
- The selected lucky runs are genuine samples; the study does not price the compute to find them.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
