# E150 Audit of E149

CAIN-42 · FIRME AI CORPORATION · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Recomputed from the published bundle `clawx.click/evidence/e149-replication-2026-11-22/` with fresh code
(`artifacts/e150/baseline/recompute_e149.py`, output `recompute_e149_output.json`):

| # | E149 claim | Recomputed |
|---|---|---|
| 1 | 256 paired primary blocks | 256 |
| 2 | 10,240 new task outcomes | 10,240 |
| 3 | +1.285 verified discoveries per 40-task block | +1.2852 |
| 4 | 168 W / 57 L / 31 T | 168 / 57 / 31 |
| 5 | exact one-sided sign test | 3.42e-14 |
| 6 | +42 % questions | +42.42 % |
| 7 | +36 % compute per discovery | +36.04 % |
| 8 | cost-aware reward −0.043 per task | −0.04299 |
| 9 | tempering share of gain | 0.9574 |
| 10 | 384/384 block content identical excluding signatures | identical; 0 problems |

**Reward audit.** Every per-task row satisfies `eff = ok − 0.3·used/budget` exactly (0 mismatches). Units: per task,
dimensionless, range [−0.3, 1]; the query penalty is budget-normalised, so a question costs more on a small budget.
Compute per decision is fixed (`n_cand = 32`), so query count is proportional to agent compute.

## G19 investigation (E149's failure preserved)

E149 preregistered "byte-identical `blocks.jsonl`". Each run signs with a fresh Ed25519 key, so the files cannot be
byte-identical; E149 reported G19 = FAIL and that stands. The E150 comparator is narrow:

| Compared | Rule | E149 result |
|---|---|---|
| Experiment data | every record identical after removing **only** the key `signature` | identical, 384/384 |
| Key sets | identical per record | identical |
| Signature format | both values must be 128-hex Ed25519 signatures | yes |
| Signatures | expected to differ (different keys) | all 384 differ |
| Task identity | `tasks_sha256` identical | identical |
| Source/config | both runs from `git archive 536ce69f1`, frozen hashes checked | identical |
| Signing keys, run timestamps, run records | expected to differ; reported, not compared as data | differ |

Any extra differing field, missing key or malformed signature fails the comparison, so stripping signatures cannot
hide a change in substantive data. E150 preregisters this comparator from the start.
