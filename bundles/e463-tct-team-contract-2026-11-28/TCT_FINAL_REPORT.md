# TCT Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**TEAM_CONTRACT_SUPPORTED** (preregistered). TEAM solves **870 / 864** of 1,000 against
MARGINAL **695 / 729**, CLOSED **709 / 730**, TRUST **685 / 709**,
COLD **807 / 763**, and an oracle **895 / 885**. The compatible pair is admitted on
both salts (['A6', 'A8'] / ['A6', 'A8']) after 60 joint probes per finalist, and the marginal
composition of the two strongest individuals fails on the composite family
(15 / 20 of 200).

## Hypotheses

- **H1_team_beats_marginal**: SUPPORTED
- **H2_team_beats_closed**: SUPPORTED
- **H3_team_beats_trust**: SUPPORTED
- **H4_true_pair_admitted**: SUPPORTED
- **H5_near_oracle**: SUPPORTED
- **H6_integrity_and_no_authority**: SUPPORTED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e463-tct-team-contract-2026-11-28/>
- Auditor: `verify_tct_offline.py` (re-derives the half world from the salts, replays all six arms, the two-stage
  admission, every probe and row, every memory chain, hypothesis and the verdict)
- Generated: 2026-11-28T15:13:33Z

## Limits

- Constructed microcosm: four single-agent exact-DNF families and one composite six-term family that needs two halves.
- A task outcome is a deterministic competence draw from the committed salt; the study measures admission and routing, not solver quality.
- Agents are deterministic with declared half competences and a declared compatibility matrix; not LLM agents.
- The incompatibility of (A6,A7) is designed, so the failure of marginal composition is structural, not discovered.
- TEAM probes all 30 ordered newcomer pairs at 12 tasks each; that fixed cost is reported separately from the task budget.
- Two salts on one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
