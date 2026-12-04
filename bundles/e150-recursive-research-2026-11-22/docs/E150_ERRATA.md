# E150 Errata (2026-11-23)

The sealed bundle is unchanged. These correct statements made about it.

1. **Non-inferiority overstated.** H4 was preregistered on the point estimate (D3 − G0 ≥ −5 points). D3 found 14 vs 19
   of 160 (−3.1 points, 95% CI −7.2 to +0.9). The interval crosses −5, so non-inferiority is not shown at 95%
   confidence. "Non-inferior", "about as many" and "no significant loss" were too strong. The compute saving stands.
   "+28% discoveries per compute" and the false-promotion difference are descriptive, without a test.
2. **Verifiers not re-run.** The baseline audit and sealed gate G1 said the E145–E149 verifiers were re-run for E150;
   G1 was a hard-coded PASS from the E149 session. Re-run 2026-11-23: E145 17/17, E146 19/19, E147 19/19, E149 23/23.
   E148 no longer completes: `candidate/agent_e148.py` was withdrawn from its public bundle (IP) on 2026-11-23.
   E149's and E150's G24 checked only E145–E149 MERKLE_ROOT.txt text, not file contents.
3. **Other hard-coded PASS gates:** G2, G3, G15, G18, G20, G22, G23 were written as PASS by the builder, not computed.
   The equivalent gates in E149 (G1, G2, G4, G5, G7, G13, G16, G17, G20) were too.
4. **Public-surface wording** ("the first measured self-improvement") means one chain, one 160-problem test, no
   replication of the D-chain effect. E156 is that replication, with a confidence-bound rule.
5. **The budget comparison was decided by configuration.** On the 160 `bool` problems G0 spent exactly 1,072 evaluations
   every time and D3 spent 670 or 212. D3's settings (10 proposals vs 16, smaller screens, early abort) cannot reach
   1,072, so "less on 160 of 160, Holm p 4e-48" was certain in advance and is not statistical evidence. Any smaller
   genome would pass it. What E150 shows is that the meta-search chose a smaller configuration under an objective that
   charged for budget; whether that costs discoveries is unresolved (item 1). No equally small hand-set control was run.
