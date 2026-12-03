# E243 — Collective Intelligence Component Ablation & Byzantine Resilience (Track F, Gate G13)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Verdict (`H07_collective_ablation_and_byzantine`):** **SUPPORTED** (strict equal budget = 24 probes/task across all 12 arms!)

- Falsifier vs Generalist: 108/108 vs 23/108 (+85/-0, Δ=+0.787, 95% CI [+0.704, +0.861], p=2.58e-26) · Holm p = `0.0`
- Falsifier vs Ensemble: 108/108 vs 24/108 (+84/-0, Δ=+0.778, 95% CI [+0.694, +0.852], p=5.17e-26) · Holm p = `0.0`
- Shared Memory vs Isolated Memory: 108/108 vs 57/108 (+51/-0, Δ=+0.472, 95% CI [+0.380, +0.565], p=4.44e-16) · Holm p = `0.0`
- Byzantine Member (With Falsifier vs Majority Vote): 108/108 vs 0/108 (+108/-0, Δ=+1.000, 95% CI [+1.000, +1.000], p=3.08e-33) · Holm p = `0.0`

| Architecture (Budget = 24/task) | Pooled Accuracy | Mean Brier (Lower=Better) | Total Evals | Comm Msgs |
|---|---|---|---|---|
| `specialist_plus_falsifier` | **108/108** | 0.0071 | 2264 | 786 |
| `shared_memory_team` | **108/108** | 0.0081 | 2264 | 676 |
| `byzantine_member_with_falsifier` | **108/108** | 0.0094 | 2264 | 110 |
| `sequential_collab` | **93/108** | 0.0471 | 2122 | 970 |
| `structured_debate` | **102/108** | 0.0734 | 2518 | 1572 |
| `specialist_plus_critic` | **72/108** | 0.2233 | 2082 | 786 |
| `isolated_memory_team` | **57/108** | 0.2789 | 2580 | 216 |
| `specialist_only` | **54/108** | 0.0812 | 2592 | 0 |
| `independent_parallel` | **30/108** | 0.3789 | 2592 | 432 |
| `specialist_ensemble` | **24/108** | 0.4514 | 2592 | 324 |
| `generalist_only` | **23/108** | 0.5734 | 2592 | 0 |
| `byzantine_member_majority_vote` | **0/108** | 0.64 | 2592 | 432 |
