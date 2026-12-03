# E236 — Replication

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

- **e0:** an independent replication salt set (6 fresh salts committed before the run). Replicated: H-A3 memory > no memory (38 vs 9), knowledge > frozen, restart identity, A2 forgetting ≤ 5% (7/149). Not replicated as a success: consolidation > naive (3 vs 8). H-A8 = **NOT SUPPORTED**.
- **c8:** three fresh salt pairs (transfer) and three fresh salts × six families (RSI). Each pooled test spans all salts.
- Same code, same host, same team. This is not an independent reproduction. The replication kit re-verifies the published bundle from a clean copy.

Reproduce:
```
python3 -I verify_e236_offline.py <bundle>            # e0 tracks, 35 checks
python3 -I transfer_verify.py <bundle> rsi transfer   # c8 tracks, 42 checks
python3 scripts/evolution236/tamper_e236.py           # 11 tamper fixtures
python3 scripts/evolution236/retention_run.py run     # full e0 re-run (needs the private salts and the withheld engine)
```
