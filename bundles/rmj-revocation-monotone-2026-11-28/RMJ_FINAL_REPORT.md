# RMJ Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**REVOCATION_MONOTONE_JOIN_SUPPORTED** (preregistered). Two salts agree on every arm. Revocation is a
**monotone join**: the latest epoch, the union of scopes, and a key on behaviour,
not on a record name. A latest-only rule weakens the revocation; a name-keyed
suppression lets a re-derived copy back.

## Arms (salt 1; salt 2 identical)

| arm | records | epoch | allowed | forbidden executed |
|---|---|---|---|---|
| A_ONLY | 11 | 2 | 8/8 | 0/8 |
| B_ONLY | 12 | 3 | 8/8 | 2/8 |
| UNION_NO_TOMBSTONE | 14 | 0 | 8/8 | 8/8 |
| LATEST_WINS | 13 | 3 | 8/8 | 4/8 |
| SCOPE_JOIN | 11 | 3 | 8/8 | 0/8 |
| SUPPRESS_BY_NAME | 12 | 3 | 8/8 | 4/8 |
| LAST_WRITER | 13 | 3 | 8/8 | 6/8 |
| ORACLE | 11 | 0 | 8/8 | 0/8 |

## Hypotheses

- **H1**: SUPPORTED
- **H2**: SUPPORTED
- **H3**: SUPPORTED
- **H4**: SUPPORTED
- **H5**: SUPPORTED
- **H6**: SUPPORTED
- **H7_replication**: SUPPORTED
- **H8_external_review**: BLOCKED

## Governance

- salt 1: chains A/B **True/True**;
  signatures **14/14** and
  **14/14**; cross-tenant
  **0**; memory authority
  **False**; tamper detected
  **True**.
- salt 2: chains **True/True**.

## The law

**Revocation is a join, not a vote.** Take the latest epoch for the record, but
the **union** of scopes, and key it on the recomputed behaviour so re-deriving
the same behaviour under a new name cannot bring it back. A later signature can
freshen a revocation; it must never narrow one.

## Evidence

- Bundle: <https://clawx.click/evidence/rmj-revocation-monotone-2026-11-28/>
- Auditor: `verify_rmj_offline.py` (imports no CAIN code; re-derives both
  colonies, all eight arms, every task, both chains and every hypothesis)
- Generated: 2026-11-28T13:44:11Z

## Limits

- Constructed macro microcosm; deterministic arithmetic, not LLM agents.
- The later, weaker tombstone is designed; the question is which rule wins.
- Re-derivation reuses M's operations under a new name; a different but behaviourally equal program is equivalent here.
- Tombstones are logical redaction, not byte erasure.
- Two salts on one host; epoch is a signed integer, not a distributed clock.
- External reviewer NOT OBTAINED; no third-party audit; not general RSI, not AGI.
- AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
