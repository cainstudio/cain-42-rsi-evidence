# ASCENT-1 — four generations of discovery-process improvement

**Status:** AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.

**Verdict: `LEVEL_E_NOT_SUPPORTED` (3/6).**

The discovery process is a Beta prior over the 72 declared map rules. Four generations run on
fresh development families; the prior is carried and updated after each. Compute-matched control:
four independent uniform searches (same total budget), best by dev.

## Held-out capability (mean over 24 lineages)

| arm | salt 1 | salt 2 |
|---|---|---|
| FROZEN | 0.2193 | 0.2648 |
| CM_UNIFORM | 0.3691 | 0.3929 |
| RANDOM_PRIOR | 0.3408 | 0.3624 |
| CARRIED | 0.3485 | 0.3842 |

## Paired contrasts

- **salt1**: CARRIED−CM -0.021 (NEGATIVE), CARRIED−RANDOM_PRIOR +0.008, CARRIED−FROZEN +0.129, process G3−G0 -0.008 (INFORMATIVE_NULL)
- **salt2**: CARRIED−CM -0.009 (INFORMATIVE_NULL), CARRIED−RANDOM_PRIOR +0.022, CARRIED−FROZEN +0.119, process G3−G0 -0.009 (INFORMATIVE_NULL)

## Finding

Carrying and updating the discovery prior did **not** make the discovery process better: the
G3 map was slightly **worse** than the G0 map on the fixed validation set (−0.008/−0.009), and a
compute-matched set of independent searches beat the carried process on held-out (−0.021 on salt 1).
The carried arm does beat the frozen baseline (+0.129/+0.119), so *search* helps; *recursive
improvement of the search* does not. This replicates and strengthens E246-X.

## Limits

- constructed optimisation microcosm; declared rule grammar
- the 'discovery process' is a Beta prior over the declared rule space, not free code
- four generations on fresh development instances; held-out family is a fresh mixture (near transfer)
- 24 lineages/salt account for search variance; two salts on one host
- no external reviewer, no independent reproduction, no third-party audit
- AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.
