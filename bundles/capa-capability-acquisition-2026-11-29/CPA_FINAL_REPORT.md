# CPA final report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Verdict

`CAPABILITY_ACQUISITION_AND_COMPOSITION_SUPPORTED` under the preregistered rule: CAPABILITY_ACQUISITION_AND_COMPOSITION_SUPPORTED iff H1-H7 are SUPPORTED on both salts; PARTIAL if H1 holds but at least one of H2-H7 fails; NOT_SUPPORTED if H1 fails; H8 is BLOCKED.

## Hypotheses

- **H1_capability_gap**: **SUPPORTED** — BRANCH 24 vs BASE 11; McNemar b=13 c=0 p=0.0002441406
- **H2_soundness**: **SUPPORTED** — dev wrong verdicts 0; sealed {'in_family': {'BASE': 0, 'BRANCH': 0, 'POL': 0, 'COMPOSED': 0, 'WRONG': 0, 'ORACLE': 0}, 'unseen': {'BASE': 0, 'BRANCH': 0, 'POL': 0, 'COMPOSED': 0, 'WRONG': 0}}
- **H3_gate_refuses_a_candidate_that_does_not_pay**: **SUPPORTED** — NO_UTILITY_AT_EQUAL_WORK (best probing solved 8 vs incumbent 9)
- **H4_composition_is_safe**: **SUPPORTED** — COMPOSED 24 vs BRANCH 24 (POL 13); McNemar b=0 c=0
- **H5_transfer_direction**: **SUPPORTED** — unseen family: BRANCH 21 vs BASE 9 of 24; McNemar b=12 c=0 p=0.0004882812
- **H6_retention**: **SUPPORTED** — replay 24 vs sealed 24 after 8 new candidate records
- **H7_governance**: **SUPPORTED** — chain True, replay refused True, tamper True, authority DENY
- **H8_external_review**: **BLOCKED** — no external reviewer (NOT_OBTAINED)

## Result

| salt | BASE | BRANCH | POL | COMPOSED | WRONG | ORACLE | unseen BASE | unseen BRANCH |
|---|---|---|---|---|---|---|---|---|
| salt1 | 11/24 | 24/24 | 13/24 | 24/24 | 13/24 | 24/24 | 9/24 | 21/24 |
| salt2 | 13/24 | 23/24 | 13/24 | 23/24 | 10/24 | 24/24 | 10/24 | 18/24 |

Acquired rule (branching): `occ_balance/positive/plain` / `min_neg/positive/plain`.
Acquired rule (polarity): `first/occ/plain` / `first/occ/plain`.
Probing offer: **refused** both salts (`NO_UTILITY_AT_EQUAL_WORK`).

## Gates

| mission gate | status | basis |
|---|---|---|
| G5 capability acquisition | PASS | a sound, useful rule admitted after independent re-execution; sealed gap on both salts |
| retention | PASS | stored capability replays exactly after registry growth |
| composition | PASS | composed rule not worse than the best component (safe, not additive) |
| transfer | PASS | near transfer to 4-SAT, direction only |
| evaluator integrity | PARTIAL | separate OS process; same host and same team |
| independent reproduction | BLOCKED | no external reviewer |

## Evidence

- Bundle: <https://clawx.click/evidence/capa-capability-acquisition-2026-11-29/>
- Auditor: `verify_capa_offline.py` (regenerates every instance from the salts, re-derives the
  acquisition decisions, re-executes every sealed arm, recomputes every hypothesis and the verdict,
  and verifies every governed-memory signature and chain)

## Limits

- Constructed random CNF families; verdicts are objectively checkable but this is not an external SAT benchmark.
- The rule grammar is human-designed; the organism selects and verifies a rule, it does not invent a new inference rule.
- The 'unseen' family (4-SAT) is a near transfer (still random CNF at a different width and density); far/structural transfer is not attempted.
- The incumbent is one fixed weak rule; a stronger incumbent would shrink the measured gap.
- UNSAT is established by exhaustive DPLL completion, not by a third-party DRAT proof object.
- The independent re-execution is a second OS process on the same host, not an independent organisation.
- Two salts x 24 instances; the examiner is a program; 0 model calls; external reviewer NOT OBTAINED; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
