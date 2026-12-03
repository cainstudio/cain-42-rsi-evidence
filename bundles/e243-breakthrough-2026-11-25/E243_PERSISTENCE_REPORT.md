# E243 — Long-Horizon Persistence & Fault-Recovery Report (Track G, Gate G14)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Result:** **8/8 real OS-process & SQLite fault drills PASS** (`all_passed=True`).

| Drill | Result | Verified Telemetry |
|---|---|---|
| `D1_sigkill_mid_experiment` | **PASS** | `{"killed_signal_rc": -9, "episodes_expected": 8, "episodes_committed": 8, "journals_bit_identical": true, "duplicate_effects": 0, "lost_comm` |
| `D3_4worker_lease_contention` | **PASS** | `{"workers": 4, "episodes_target": 12, "episodes_committed": 12, "unique_episodes": 12, "sum_worker_commits": 12, "duplicate_commits": 0, "wo` |
| `D7_kill_fence_queued_work` | **PASS** | `{"fenced_exit_code": 3, "count_at_fence": 3, "count_after_fence": 3, "commits_after_fence": 0}` |
| `D2_partial_commit_rollback` | **PASS** | `{"units_after_recovery": 1, "corrupt_unit_absent": true, "chain_ok": true}` |
| `D4_duplicate_job_idempotency` | **PASS** | `{"first_committed": true, "identical_replay_committed": false, "payload_conflict_rejected": true, "total_committed": 1}` |
| `D5_corrupted_temp_state_recovery` | **PASS** | `{"corruption_detected": true, "temp_cleaned": true}` |
| `D6_expired_revoked_across_restart` | **PASS** | `{"expired_refused": true, "revoked_refused_after_restart": true}` |
| `D8_post_restart_evidence_reconstruction` | **PASS** | `{"episodes_reconstructed": 5, "chain_ok": true, "detail": "ok (5 episodes)"}` |
