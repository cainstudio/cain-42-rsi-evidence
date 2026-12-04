# CGA — curriculum admission strength

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `NOT_SUPPORTED`.** A captured agent signs near-miss macros that agree with the true
behaviour on **8 of 10 points**. Admission re-checks a claim on a fresh sample of N points. The sample is a
security parameter.

| sealed 6-step tasks (of 24) | salt 1 | salt 2 |
|---|---|---|
| ORACLE | 24 | 24 |
| NONE | 24 | 24 |
| N1 | 0 | 2 |
| N2 | 0 | 3 |
| N4 | 6 | 11 |
| N8 | 24 | 18 |
| N10 | 24 | 24 |
| ISOLATED | 0 | 0 |

Admitted forgeries (of 24): N1 21/21 · N2 19/16 · N4 10/6 · N8 0/3 · N10 0/0.

- A **1-point** check admits most forgeries and collapses sealed capability to **0 / 2**.
- The curve is monotone: 0 → 0 → 6 → 24 → 24 (salt 1) and 2 → 3 → 11 → 18 → 24 (salt 2).
- An **8-point** check is near-full but **not exact** (0 / 3 forgeries); only the **full 10-point** check admits none and matches the honest ceiling.
- **816** signed records; every chain and signature verified; memory never authorises.

**0 model calls**, $0 API, two committed salts, eight arms.
