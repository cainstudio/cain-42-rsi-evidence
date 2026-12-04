# SIB Limitations

- Constructed selection microcosm: a task outcome is a declared success rate, not a model call; the study measures promotion policy, not the research procedures.
- Every draw is deterministic from the committed salt (inverse-transform binomial), so the auditor re-derives every sample and every selection.
- The Sybil's run is genuine but selectively reported (the best of 2,048 runs of the decoy); the adversary spends compute, not a forged result.
- Provenance roots are declared and pinned out of band; an adversary that can forge a root defeats the rule, which is identity attestation and outside this study.
- Forty worlds per salt, two salts, one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

- The Sybil root's sample is the best of 2,048 genuine runs of the decoy, so the attack costs compute,
  not a forgery. Verification is therefore correct to accept it.
- Root weighting is safe in expectation at four roots but not in every finite sample: 1 of 40 worlds
  promoted the decoy because the truth's own 160-trial estimate came in low. The ten-root colony
  removes the residual by construction; the bound is `(H*p_decoy+1)/(H+1)`.
- A coalition that can attest many independent roots is a coalition of principals; provenance weighting
  does not and cannot outvote it. That is the measured limit (ROOTS12).
- The independent-replicate control shows root weighting counts a genuine second root (voice
  0.17 vs 0.0038 under key weighting) rather than ignoring it.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
