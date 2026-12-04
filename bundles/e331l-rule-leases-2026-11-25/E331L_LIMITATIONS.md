# E331-L limitations

1. constructed exact-DNF worlds; two grammars; truthful oracles only
2. one drift at use 30 in a 60-use mission; literal and term changes; other timings, magnitudes and multiple drifts are not tested
3. a lease re-queries sampled rows; if the sampled rows all agree with the stale rule the lease passes and the use is wrong (a measured false negative, not a proof)
4. the lease verifies the accepted rule, not the correctness of the action itself
5. recovery uses the E331-D suffix rule; a failed recovery halts the mission (fail closed)
6. the horizon and lease sizes are fixed; the frontier is measured at three lease sizes, not optimised
7. truth is used only for scoring; same team wrote worlds, policies and verifier
8. one host; 0 model calls; 0 API spend; not general intelligence
9. external reviewer NOT OBTAINED; no third-party audit

## Specific to this study

* A lease is a sample. It can miss a drift whose differing rows are not sampled; the
  0.6 residual wrong uses in LEASE_8 is that false negative, not noise.
* The lease verifies the accepted rule, not the correctness of the action itself.
* One drift at use 30; repeated drift, drift at another use, and drift during recovery are
  not tested.
* Three lease sizes and one batch size; the frontier is measured, not optimised.
* `LEASE_8_HALT` is a deliberate availability comparison, not a recommended policy.
* Constructed worlds; same team; one host; no external reviewer; no AGI or RSI claim.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
