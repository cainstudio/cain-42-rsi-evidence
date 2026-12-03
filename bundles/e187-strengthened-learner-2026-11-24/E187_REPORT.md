# E187 — strengthening the learner

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

Neither proposed strengthening is adopted: duplicate-free search made no reliable difference and the capped utility library was numerically worse on both salts (H1-H3 not supported). The existing first-found learner, tested on deeper unseen tasks with development-only promotion, improved in five consecutive generations on both salts (2.8% to 25-27% of sealed tasks) and beat frozen search given the same total compute (6-7%) in 20 of 20 domains on each salt. Part of that gain is expected by construction, because tasks reuse six hidden concepts; about three quarters of the sealed tasks remain unsolved.

- H1 (utility-dedup final > first-naive final): NOT_SUPPORTED
- H2 (first-dedup final > first-naive final): NOT_SUPPORTED
- H3 (utility-naive final > first-naive final): NOT_SUPPORTED
- H4 (first-dedup final > its matched_total): SUPPORTED
- H5 (first-dedup: at least 3 consecutive generation steps with Holm p<0.05 (5 steps)): SUPPORTED

## Means (share of sealed tasks solved, G0..G5)
- main none-naive: [0.018]; matched total compute n/a
- main none-dedup: [0.028]; matched total compute n/a
- main first-naive: [0.018, 0.07, 0.134, 0.167, 0.204, 0.244]; matched total compute 0.051250000000000004
- main first-dedup: [0.028, 0.074, 0.144, 0.189, 0.23, 0.25]; matched total compute 0.06
- main utility-naive: [0.018, 0.062, 0.133, 0.175, 0.194, 0.194]; matched total compute 0.051250000000000004
- main utility-dedup: [0.028, 0.074, 0.174, 0.192, 0.21, 0.21]; matched total compute 0.06
- rep none-naive: [0.021]; matched total compute n/a
- rep none-dedup: [0.028]; matched total compute n/a
- rep first-naive: [0.021, 0.081, 0.135, 0.194, 0.253, 0.285]; matched total compute 0.058750000000000004
- rep first-dedup: [0.028, 0.093, 0.141, 0.188, 0.24, 0.273]; matched total compute 0.06874999999999999
- rep utility-naive: [0.021, 0.08, 0.155, 0.198, 0.218, 0.216]; matched total compute 0.06
- rep utility-dedup: [0.028, 0.101, 0.158, 0.196, 0.206, 0.224]; matched total compute 0.06874999999999999

## Limits
- 2-domain smoke on a throwaway salt before freeze: utility learning looked worse or equal, dedup slightly better; H1 and H3 may well fail
- learner stores macros in a domain with planted reusable concepts, so some gain over frozen is expected by construction
- 20 domains per salt: low power; same team; $0; one host; no external review
- H4 and H5 measure the existing learner; they are not a strengthening.
- The utility arm is capped at 32 entries and searches macros first, the first-found arm is uncapped: the result says this capped implementation is worse, not that utility selection is worse in general.
- With 20 domains, H2 is inconclusive, not evidence of equality.
- Independent same-team recompute by another session: 78/78 values match.
