# CMJ Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**COLONY_MERGE_JOIN_SUPPORTED** (preregistered). Salt 1 and salt 2 are identical on every
row below. JOIN keeps 32 verified behaviours from 43 concatenated records,
solves 32/32 sealed tasks (8/8 cross), is order-invariant and idempotent,
surfaces the name conflict, and rejects the trusted import. Each colony alone
solves 16/32 and 0/8 cross.

## Capability table (salt 1)

| arm | records | solved | cross | search pairs |
|---|---|---|---|---|
| A_ONLY | 21 | 16/32 | 0/8 | 441 |
| B_ONLY | 21 | 16/32 | 0/8 | 441 |
| CONCAT | 43 | 32/32 | 8/8 | 1024 |
| NAME | 32 | 32/32 | 8/8 | 961 |
| LATEST | 32 | 32/32 | 8/8 | 961 |
| JOIN | 32 | 32/32 | 8/8 | 1024 |
| JOIN_TRUSTED | 32 | 24/32 | 4/8 | 1024 |
| JOIN_PRUNE | 32 | 32/32 | 8/8 | 484 |
| JOIN_TRUSTED_FAIL | 32 | 24/32 | 4/8 | 441 |
| ORACLE | 32 | 32/32 | 8/8 | 1024 |

## Hypotheses

- **H1**: SUPPORTED — JOIN 32 records, CONCAT 43, ORACLE solved 32 | salt2: JOIN 32 records, CONCAT 43, ORACLE solved 32
- **H2**: SUPPORTED — JOIN distinct order hashes 1, NAME 2 | salt2: JOIN distinct order hashes 1, NAME 2
- **H3**: SUPPORTED — merge(merge(A,B),A) canonical equal: True | salt2: merge(merge(A,B),A) canonical equal: True
- **H4**: SUPPORTED — cross JOIN 8/8, A 0/8, B 0/8 | salt2: cross JOIN 8/8, A 0/8, B 0/8
- **H5**: SUPPORTED — conflicts JOIN 1, NAME 0, LATEST 0 | salt2: conflicts JOIN 1, NAME 0, LATEST 0
- **H6**: SUPPORTED — trusted cross 4/8 vs JOIN 8/8; poison present trusted True, joined False | salt2: trusted cross 4/8 vs JOIN 8/8; poison present trusted True, joined False
- **H7**: SUPPORTED — chains True/True, signatures 21/21 and 22/22, tenant 0, tamper True | salt2: chains True/True, signatures 21/21 and 22/22, tenant 0, tamper True
- **H9**: SUPPORTED — pairs JOIN 1024 -> prune 484, solved 32 vs 32, trusted-fail 24 | salt2: pairs JOIN 1024 -> prune 484, solved 32 vs 32, trusted-fail 24
- **H8_replication**: SUPPORTED — every core hypothesis holds on both salts
- **H10_external_review**: BLOCKED — external reviewer NOT OBTAINED

## Governance

- salt 1: chains A/B **True/True**;
  signatures **21/21** and
  **22/22**;
  cross-tenant rows **0**; memory authority
  **False**; tamper detected
  **True**.
- salt 2: chains **True/True**;
  signatures **21/21** and
  **22/22**; tamper
  **True**.
- process drill: 4 distinct OS PIDs, 19 rows
  (expected 20), chain **True**.

## The law

**A merge is a join over behaviour, not a vote over names.** Two colonies can
rejoin one governed memory only if the merge (1) keys on recomputed behaviour,
(2) keeps every verified record, (3) surfaces a name collision instead of
letting the last writer win, and (4) recomputes an incoming claim rather than
trusting its signature. A signature proves authorship; only recomputation
proves truth.

## Evidence

- Bundle: <https://clawx.click/evidence/cmj-colony-merge-2026-11-28/>
- Auditor: `verify_cmj_offline.py` (imports no CAIN code; re-derives both colonies,
  all ten arms, every task, both chains and every hypothesis from the revealed salts)
- Generated: 2026-11-28T12:59:21Z

## Limits

- Constructed unary-map microcosm over Z/1009; deterministic arithmetic, not LLM agents.
- The alpha/beta family split is disjoint by construction: the cross-family gap is a property of the design, so the capability ladder is not evidence of general intelligence.
- A task is a known 8-step pipeline; composition is a four-step half lookup in the memory, not open-ended program synthesis.
- The poison is one designed trusted import that claims a true behaviour and stores different operations; it is a declared weak adversary, not an optimal one.
- The false failure is a declared claim that a true macro is useless; pruning is modelled, not timed.
- Two salts on one host; the merge is verified against a locked canonical set, not an external CRDT proof.
- External reviewer NOT OBTAINED; no third-party audit; not general RSI, not AGI.
- AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
