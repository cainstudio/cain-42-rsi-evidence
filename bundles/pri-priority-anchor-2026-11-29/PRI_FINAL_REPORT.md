# PRI Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**PRIORITY_ANCHOR_SUPPORTED**. Wrong awards (s1/s2, of 144): TIMESTAMP 144/144; ARRIVAL 144/144; ANCHOR 0/0; ANCHOR_REQUIRED 0/0. Anchors: ANCHOR 288/288; ANCHOR_REQUIRED 144/144.

## Hypotheses

- **H1_a_declared_time_is_captured**: SUPPORTED\n- **H2_an_anchor_resolves_priority**: SUPPORTED\n- **H3_requiring_an_anchor_is_cheaper**: SUPPORTED\n- **H4_the_two_clocks_disagree**: SUPPORTED\n- **H5_integrity_and_no_authority**: SUPPORTED\n- **H6_external_review**: BLOCKED

## Evidence

- Bundle: <https://clawx.click/evidence/pri-priority-anchor-2026-11-29/>
- Auditor: `verify_pri_offline.py` (rebuilds the claims, the two clocks and all five policies over 2 salts × 12 worlds; verifies the manifest, file hashes/Merkle, salt commitments, every memory chain/signature and every publish/anchor record)
- Generated: 2026-11-28T22:25:32Z

## Limits

- Constructed priority microcosm; twelve events; the backdater declares an earlier time and anchors later.\n- The anchor service is trusted to record submission time; a colluding anchor is not tested.\n- ANCHOR_REQUIRED models a backdater that refuses to anchor its claim; a backdater that anchors early is not modelled.\n- Two salts x 12 worlds on one host; the examiner is a program, not an independent human reviewer.\n- 0 model calls; external reviewer NOT OBTAINED; no third-party audit; not general RSI.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
