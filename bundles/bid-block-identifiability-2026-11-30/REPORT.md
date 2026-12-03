# BID-1 - which block budgets are identifiable

Verdict: `BLOCK_IDENTIFIABILITY_CORRECTED` (6/6)

PWR-1 solved for independent blocks on all 50 contrasts. That decomposition needs repeated blocks. CMP-1 and XGR-1 have **one pair per block** (24 contrasts, within-block df = 0), so the between-block and within-block variances are unidentifiable and a between-block share of 1.0 is an artifact.

On the 26 identifiable contrasts (PRS-1 and META-1) the median budget is **14** blocks, with 20 of 26 reachable at <=48. PWR-1's overall median of 79 was inflated by mixing in the singleton contrasts. For the 24 singleton contrasts the honest statement is plain sample size: median **678** pairs for 80% power at 5 points, 17 of 24 above 500.

The design fix is more independent *pairs* there, or a repeated-block design; not 'more blocks' in the sense PWR-1 used.

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL
