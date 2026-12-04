# TCL — the team-contract lease: re-verify before you trust a team

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

**Preregistered verdict: `TEAM_LEASE_SUPPORTED`.** A compatible pair is admitted once. At mission 2 one
member **silently decays** (A8 half-B 0.92 → 0.35), so the incumbent (A6,A8) falls from 0.874 to
0.3325 while the challenger (A9,A7) is 0.665. Nothing announces it.

| composite family (of 200) | salt 1 | salt 2 | probes (salt 1) |
|---|---|---|---|
| ORACLE (knows the drift) | 149 | 143 | 0 |
| **LEASE (re-verify + confirm)** | **149** | **143** | **696** |
| READMIT (re-admit every mission) | 149 | 143 | 2520 |
| PERMANENT (never re-verify) | 103 | 118 | 504 |
| COLD (re-learn from scratch) | 94 | 77 | 0 |

- **LEASE recovers the oracle** at **696 / 696** probes — **27.6%** of
  re-admitting from scratch — and beats holding the stale contract by **+46 / +25** composite tasks.
- **The drift is detected at mission 2**, one mission after it happens, and the contract is renewed to
  **['A9', 'A7'] / ['A9', 'A7']** (joint 0.665 under the drift).
- **Holding a contract forever loses 30.9% / 17.5% of the capability.**
  A colony that re-learns from scratch is trapped by its own pre-drift evidence (94 / 77).
- **Governance:** every memory verifies; replay refused; tamper detected; **no authority from memory**.

**0 model calls**, $0 API, two committed salts, five arms.

## The law

**Authority is a lease, not a permission.** A contract is evidence at admission, not evidence forever.
Re-verifying the incumbent against its strongest challengers costs a fraction of re-admitting, and
a confirmation stage is required: a 12-probe screen alone can miss a real 2× drop.

## Limits

Constructed microcosm; a task outcome is a deterministic competence draw, so this measures **lease
and renewal, not solver quality**; agents are deterministic with declared halves and one designed
drift, **not LLM agents**; only the incumbent + two runner-up pairs are re-probed; two salts on one
host; **not general RSI**; external reviewer **NOT OBTAINED**.
