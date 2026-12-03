# P-3 - the transfer matrix (OMEGA seal pending)

**Verdict: TRANSFER_MATRIX_NOT_POSITIVE** . AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL . 0 model calls . external review NOT OBTAINED.

3 source families x 3 target families x 2 salts x 3 lineages = 54 cells; 16 held-out tasks per cell;
the policy chosen on the source family is evaluated on every target against the frozen baseline.

- within-type mean delta **-0.056**
  (wins 3, losses 5)
- cross-type mean delta **+0.028**
  (wins 7, losses 8)
- **13 of 54 cells regress**; worst cell
  -4

A positive cross-family mean coexists with 8 cross-family losses: the pattern RecurSciBench reports,
reproduced on CAIN's own tasks. The mean is not the finding; the matrix is.

Per cell: `{"F2->F2": {"mean_delta": -0.16666666666666666, "n": 6}, "F2->F3": {"mean_delta": 0.16666666666666666, "n": 6}, "F2->F4": {"mean_delta": -0.16666666666666666, "n": 6}, "F3->F2": {"mean_delta": 0.3333333333333333, "n": 6}, "F3->F3": {"mean_delta": 0, "n": 6}, "F3->F4": {"mean_delta": 0, "n": 6}, "F4->F2": {"mean_delta": -0.3333333333333333, "n": 6}, "F4->F3": {"mean_delta": 0.16666666666666666, "n": 6}, "F4->F4": {"mean_delta": 0, "n": 6}}`

## Limits
Constructed DNF families; declared policy space; two salts on one host; transfer of a selected *policy*,
not of a portable capability object; no external reviewer; 0 independent reproductions.
