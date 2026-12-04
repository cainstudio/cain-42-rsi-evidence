# E354-B — PBFT Monotonic View-Change Safety & Live Dual-Cluster Verification

**FIRME AI CORPORATION · CAIN-42 is an AGI–RSI research organism · AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: NOT_SUPPORTED.**

## Summary
- **H1 (Monotonic `pbft_left_view` & No Step-Down):** 10/10 SQLite monotonic sequences passed; 5/5 stale-`NEW_VIEW` anti-entropy scenarios refused step-down and refused lower-view voting (**SUPPORTED**).
- **H2 (Backup + Primary Left-View Refusal):** 8/8 adversarial left-view scenarios refused all `PRE_PREPARE` / `PREPARE` / `COMMIT` signing across crash-restarts (**SUPPORTED**).
- **H3 (Healed-Partition Primary-Resignation Liveness):** 3/3 partition-and-heal scenarios converged to one identical application state hash with `ALLOW` (**SUPPORTED**).
- **H4 (Byzantine Fuzzing):** 40 fresh `pbft_fuzz.py` seeds across all 4 Byzantine positions (`n1..n4`) — **0 findings**, all `safe=True`, `post_fuzz=ALLOW` (**SUPPORTED**).
- **H5 (Live Dual-Cluster Verification on `mr-253d410`):** 0/2 time-separated samples `SAFE` across BOTH `cain-mr-03` (4/4, views [3051], heights [802308, 802312, 802315, 802316]) and `cain-mr-01` (4/4, views [1535], heights [143755, 143755, 143755, 143755]) (**NOT_SUPPORTED**).
- **H6 (Fresh 48h Soak Checkpoint-0000):** `soak-multiregion-48h-2026-11-26` verified `VERDICT: RUNNING (0.026 of 48.0 h, all checkpoints valid so far)` (**SUPPORTED**).
- **H7 (Independent Witness & External Review):** **BLOCKED** (`0` independent witnesses, `NOT_OBTAINED`).

## Limits
- Infrastructure safety verification, not an intelligence or AGI capability result; AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.
- cain-mr-03 remains quarantined for customer anchoring until the full 48-hour soak (soak-multiregion-48h-2026-11-26) finishes and verifies offline; checkpoint-0000 only establishes a clean start.
- Historical seq 386,367 safety violation on cain-mr-03 is preserved on cain-mr3-node-1 as forensic evidence and is not undone.
- Both PBFT clusters (cain-mr-03 and cain-mr-01) are operated by FIRME AI CORPORATION in one administrative domain; independent witness cosignatures remain 0 until human-sent Witness Network onboarding completes.
- 0 model calls, $0.00 API spend, no third-party audit, no SOC 2 or ISO 42001 certification.
- Engine source code is withheld from public evidence bundles per IP guard G7.
