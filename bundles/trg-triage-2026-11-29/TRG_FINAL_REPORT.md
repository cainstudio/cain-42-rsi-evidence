# TRG Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**TRIAGE_SUPPORTED**. True/null (s1/s2): GATE 208/21 · 193/26; HUMAN_ALL 225/64 · 228/68; TRIAGE 193/7 · 182/7; REVERSE 193/7 · 182/7. Reviews: triage 229/219 vs human 480/480 and reverse 289/296.

## Hypotheses

- **H1_the_human_alone_passes_more_nulls**: SUPPORTED
- **H2_the_triage_cuts_nulls_without_losing_much**: SUPPORTED
- **H3_the_triage_spares_the_reviewer**: SUPPORTED
- **H4_the_outcome_is_order_insensitive**: SUPPORTED
- **H5_the_cost_is_order_sensitive**: SUPPORTED
- **H6_integrity_and_no_authority**: SUPPORTED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/trg-triage-2026-11-29/>
- Auditor: `verify_trg_offline.py` (rebuilds the candidates, both trial sets, the gate, the human classifier and both compositions over 2 salts × 12 worlds; verifies the manifest, hashes/Merkle, salts, every memory chain/signature and every policy/review/promotion/gate record)
- Generated: 2026-11-28T23:28:52Z

## Limits

- Constructed 40-candidate microcosm; 20 genuine improvements and 20 nulls; 24 verified trials then 24 fresh.
- The human is the RHV reviewer: one Bernoulli per candidate with fixed sensitivity 0.95 and specificity 0.70; no fatigue, correlation or presentation effect.
- The gate is SAP's fixed fresh-evidence rule; a sequential gate would move the counts.
- Reviews and audits are counted, not priced in money or wall-clock.
- Two salts x 12 worlds on one host; the examiner is a program, not an independent reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
