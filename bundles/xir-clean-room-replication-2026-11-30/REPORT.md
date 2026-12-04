# XIR-1 — a clean-room cross-implementation replication of the streaming result

Verdict: `CLEAN_ROOM_REPLICATION_PARTIAL` (6/7 gated hypotheses).

## What was replicated

The SIA-17S/SIA-18C claim that in streaming sparse discovery a 12-sample arrival pilot keeps recall close to a uniform allocation while removing almost all of its false discoveries. The engine in `cain/xir/` was written from the published pages and snapshots only; the original engines were hashed, not read. Fresh salts.

## Primary (base condition)

- uniform: **5.95** true / **6.23** false
- pilot20: **5.65** true / **0.05** false (precision ratio 125x)
- pilot28 (the other faithful reading of 'top 28'): **5.71** true / **0.27** false

## Replication salt

- uniform: **5.88** / **6.35**
- pilot20: **5.62** / **0.05**
- pilot28: **5.77** / **0.30**

## Result

The **precision** claim replicates strongly and the published numbers are reproduced closely (uniform false 6.23/6.35 against published 6.29/6.77; pilot false 0.05/0.05 against 0.10/0.09). The **recall** claim does not: the pilot is worse than uniform by 0.30 on the primary salt, which exceeds the pre-registered 0.25 non-inferiority margin, so H1 fails and the verdict is PARTIAL. The small recall cost is real and decisive (paired CI excludes zero); the original framing 'matches recall' was a point estimate, never a non-inferiority test.

Failed gated hypotheses: ['H1_recall_non_inferior'].

AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL. No model calls.
