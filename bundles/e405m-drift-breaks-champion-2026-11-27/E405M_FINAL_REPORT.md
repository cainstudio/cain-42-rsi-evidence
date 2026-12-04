# E405-M — the drift that breaks the remembered champion

**Verdict:** `NOT_SUPPORTED` · **AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

- **H0_precondition_champion_is_the_fragile_single_procedure** — SUPPORTED
- **H1_remembered_champion_stales_under_drift** — NOT_SUPPORTED
- **H2_lease_recovers_after_drift** — NOT_SUPPORTED
- **H3_stale_score_is_the_mechanism** — SUPPORTED
- **H4_no_false_accepts_in_any_arm** — SUPPORTED
- **H5_lease_cost_is_bounded** — SUPPORTED
- **H6_memory_integrity_isolation_and_no_authority** — SUPPORTED
- **H7_replication_both_salts** — NOT_SUPPORTED
- **H8_external_review** — BLOCKED

## Series

| run | g1 | g2 | g3 | g4 | g5 | g6 |
|---|---|---|---|---|---|---|
| primary · PERMANENT | 1.00 | 1.00 | 1.00 | 2.00 | 1.00 | 1.25 |
| primary · LEASE | 1.00 | 1.25 | 1.00 | 2.00 | 1.25 | 1.00 |
| primary · ISOLATED | 1.00 | 1.50 | 1.00 | 1.00 | 0.00 | 1.00 |
| replication · PERMANENT | 2.00 | 2.00 | 1.00 | 0.50 | 0.50 | 1.50 |
| replication · LEASE | 2.00 | 2.00 | 1.00 | 1.50 | 1.50 | 1.50 |
| replication · ISOLATED | 2.00 | 2.00 | 1.00 | 1.00 | 1.50 | 1.50 |
