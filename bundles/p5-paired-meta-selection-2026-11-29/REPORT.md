# P-5 - paired meta-selection and the RSI verdict (OMEGA seal pending)

**Verdict: PAIRED_FIXES_L1** . AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL . 0 model calls . external review NOT OBTAINED.

The same three-generation loop, run twice in the same cells. Only the meta-selection seeds differ:
UNPAIRED gives each candidate policy its own campaign seed (GENESIS-2's rule); PAIRED gives all candidates
one seed on a generation (common random numbers). The candidate space, budgets, held-out family and
evaluation seed are identical.

| arm | mean held-out delta vs frozen |
|---|---|
| UNPAIRED (GENESIS-2 rule) | **-1.00** |
| PAIRED | **+1.00** |
| paired - unpaired | **+2.00** |

This is the mechanism behind GENESIS-2's L1 failure: the selection rule, not the loop, decided the verdict.
On six paired cells the paired rule moves the mean from -1 to +1 task.

## What this does not establish
It does not establish a better improver. It establishes that the previous negative L1 result was
**partly a measurement artefact**. The candidate space is unchanged and 12/54 transfer cells still regress
in P-4. RSI remains EXPERIMENTAL.

## Limits
Constructed DNF families; three generations; two salts, one host; six paired cells (small); no external
reviewer; 0 independent reproductions.
