# EBL Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**EXPERIMENT_BUDGET_LEDGER_SUPPORTED** (preregistered). LEDGER solves **313.5 / 314.25** of 480 task slots,
matching POOL **313.5 / 314.25** exactly, against STATIC **282.75 / 283.75**
and HALF **301.3333 / 301.5833**. TRUST reports **332.5833 / 331.75** but overdraws by
**80.0 / 80.0** units per world and funds **24.0 / 24.0** unbacked attempts; its
backed capability, **313.4167 / 314.25**, is the ledger's.

## Hypotheses

- **H1_ledger_beats_static**: SUPPORTED
- **H2_ledger_matches_pool**: SUPPORTED
- **H3_full_surplus_beats_half**: SUPPORTED
- **H4_solvency_is_a_ledger_property**: SUPPORTED
- **H5_integrity_and_no_authority**: SUPPORTED
- **H6_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e465-ebl-experiment-budget-ledger-2026-11-28/>
- Auditor: `verify_ebl_offline.py` (re-derives the four families and all six arms from the revealed salts, replays every
  transfer, attempt, solvency verdict and task outcome, recomputes every hypothesis and the verdict,
  and verifies every exported memory entry's SHA-256 link and Ed25519 signature)
- Generated: 2026-11-28T19:15:59Z

## Limits

- Constructed four-family microcosm; task success is a deterministic Bernoulli draw from the committed salt, so this measures budget allocation, not solver quality.
- Agents are deterministic and one per family, not LLM agents; the four hard/easy costs and the endowment are declared design parameters.
- The adversary (TRUST) inflates only A0's advertised surplus; other lie shapes are not tested.
- Transfers are generation-scoped; surplus cannot be banked across generations and a task not attempted in its generation is lost.
- POOL is a central-allocation reference, not a deployable policy; it is an upper bound on this budget.
- Two salts on one host; the auditor re-derives every row from the revealed salts.
- External reviewer NOT OBTAINED; not general RSI, not AGI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
