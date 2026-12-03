# ALN Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**NOT_SUPPORTED** (preregistered). Adaptive two-sided alignment beats a cold start (269/216 vs
233/240) and the agent-only probe (235/229); identity transfer is harmful (203/172). The
composed alignment is recovered exactly in 3/3 and
1/3 missions at [48, 32, 32]/[48, 48, 32] probe attempts. H5 (near-oracle)
is reported, not gated: 90.3% and 69.9% of the oracle.

## Hypotheses

- **H1_adaptive_beats_cold**: NOT_SUPPORTED
- **H2_two_sided_beats_agent_only**: NOT_SUPPORTED
- **H3_identity_transfer_hurts**: SUPPORTED
- **H4_alignment_recovery**: NOT_SUPPORTED
- **H5_near_oracle**: NOT_SUPPORTED
- **H6_integrity_and_no_authority**: SUPPORTED
- **H7_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/e460-aln-two-sided-alignment-2026-11-28/>
- Auditor: `verify_aln_offline.py` (replays both phases, the adaptive probe, the 576-pair search, every memory chain and every hypothesis)
- Generated: 2026-11-28T13:59:54Z

## Limits

- Constructed microcosm: Phase 1 is an exact-DNF target; Phase 2 is a symbol-sequence target of the same length band.
- The competence structure is identical by design; only the representation, the agent-to-role map and the family-slot meaning change.
- Deterministic agents with a designed competence matrix; not LLM agents.
- The probe stops at a log-likelihood margin of 6.0 or 5 rounds; other margins are not tested.
- Two salts on one host; the examiner is a program, not an independent human reviewer.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
