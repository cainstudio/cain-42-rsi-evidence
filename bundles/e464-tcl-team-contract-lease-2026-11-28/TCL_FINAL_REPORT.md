# TCL Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**TEAM_LEASE_SUPPORTED** (preregistered). LEASE solves **149 / 143** of 200 composite tasks against
PERMANENT **103 / 118**, READMIT **149 / 143**, COLD **94 / 77**, and an oracle
**149 / 143**, at **696 / 696** probes versus **2520 / 2520** for re-admission.
The drift is caught at mission 2 and the contract is renewed to ['A9', 'A7'] /
['A9', 'A7'] on the two salts.

## Hypotheses

- **H1_lease_beats_permanent**: SUPPORTED
- **H2_near_oracle**: SUPPORTED
- **H3_lease_is_cheap**: SUPPORTED
- **H4_contract_renewed**: SUPPORTED
- **H5_integrity_and_no_authority**: SUPPORTED
- **H6_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e464-tcl-team-contract-lease-2026-11-28/>
- Auditor: `verify_tcl_offline.py` (re-derives the halves and the drift from the salts, replays all five arms, the
  admission, every lease check and renewal, every row, every memory chain, hypothesis and the verdict)
- Generated: 2026-11-28T16:27:29Z

## Limits

- Constructed microcosm: four single-agent exact-DNF families and one composite six-letter family that needs two halves.
- A task outcome is a deterministic competence draw from the committed salt; the study measures lease and renewal, not solver quality.
- Agents are deterministic with declared half competences, a declared compatibility matrix and one designed drift; not LLM agents.
- The drift (A8 half-B 0.92 -> 0.35 at mission 2) is designed and silent; no other agent or half drifts.
- LEASE re-probes the incumbent and the two runner-up pairs from the admission top three at 12 tasks each; other lease schedules are not tested.
- Two salts on one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
