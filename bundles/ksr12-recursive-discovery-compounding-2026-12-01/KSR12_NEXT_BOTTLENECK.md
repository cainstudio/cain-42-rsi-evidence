# KSR-12 Next Scientific Bottleneck Analysis

**Organization:** FIRME AI CORPORATION  
**Status:** `AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED`  

## Summary of Breakthroughs vs Remaining Bottlenecks

- **Preregistered Hypotheses Supported (Holm-Bonferroni):** **16 / 20** (Not supported / Blocked: H08, H15, H16, H20)
- **Selector vs Strong Controls (`n=1,440` paired sealed tasks, `$0.00`):** `BAYESIAN_CAUSAL`=0.7104 vs `RND_EXPANDED`=0.6021, `KSR11_SELECT`=0.5326, `EXHAUSTIVE_MATCHED`=0.2653, `NR_DOUBLE (2x)`=0.5479, `ORACLE`=0.6993.
- **Second-Order Recursion (`G0 -> G6`):** `G0`=0.5326 → `G1`=0.5479 → `G2`=0.6472 → `G3`=0.7014 → `G4`=0.7104 → `G5 (fresh)`=0.6958 (vs `G0`=0.4375) → `G6 (fresh env)`=0.6951 (vs `G0`=0.4521).
- **Live 6-Domain Claude Haiku 4.5 (`n=18/18`, `$0.9519`):** `G0`=66.7% | `Blind 3x`=83.3% | `Static Trinity`=77.8% | `Witness-Only`=77.8% | `No-Mem`=77.8% | `With-Mem`=77.8% | `Full KSR-12`=77.8%.

## Remaining Bottlenecks for KSR-13+

1. **Open-World Real-Repository Code Synthesis:** Extend Wake-Sleep primitive invention from typed structural domains to multi-file real software repositories with automated property-based fuzz oracles.
2. **Higher-N Live Confirmatory Power:** Scale live interacting-defect suites from `n=18` to `n>=60` so genuine 10–15% advantages over Blind 3× clear exact McNemar + Holm-Bonferroni correction.
3. **Independent External Reproduction (Gate T = BLOCKED):** Zero outside signed attestations exist; external execution of `KSR12_EXTERNAL_REPRODUCTION_PACKAGE` is mandatory before claiming external reproducibility.
4. **Audit Mirror DNS:** Provision registrar DNS for `audit.cainstudio.online`.
