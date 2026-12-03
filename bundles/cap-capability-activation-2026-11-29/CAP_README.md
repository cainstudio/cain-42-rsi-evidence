# CAP — capability activation

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL** · `cap-capability-activation-2026-11-29`

**Verdict `CAPABILITY_ACTIVATION_VERIFIED_IMPROVER_NOT_SUPPORTED`.** The registry now drives execution, and it refuses what the evidence
does not support; the improver does not pay for itself at this budget.

| | |
|---|---|
| tasks solved by the plane (of 5) | **[1.0, 0.9167, 1.0, 0.8125, 1.0]** |
| tasks solved by the ungated baseline | **[0.0, 0.0, 0.0, 0.0, 0.0]** |
| gated T2 | refused **48/48** worlds, 0 executions |
| signed invocation traces | **480**, chain verified |
| fresh-plane replay | **0.9271** on new worlds, all records recovered |
| legacy snapshots normalized | **5**, 0 originals edited |
| improver M0 → M1 → M2 | **0.2041 → 0.2344 → 0.2344** at equal pulls |

`python3 -I verify_cap_offline.py artifacts/cap/bundle`
