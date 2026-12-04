# E402-R Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**CROSS_HOST_EPOCH_ROTATION_SUPPORTED.** The remote host alone verified 8 entries (8 signatures, intact chain, 8/8 proofs)
against two chained, notarized epoch roots. The epoch-1 proof remained valid after epoch 2; a
wrong-epoch proof, a tampered entry and a truncated copy were rejected. The auditor passed
**12/12 checks passed** and rejected a tampered export
(**10/12 checks passed**).

## Honest limits

- Two hosts in one administrative domain; four real in-process PBFT engines; the epoch signer is a study key.
- The log is appended over SSH with no distributed transaction.
- The proof shows membership in the epoch root and chain, not truth.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

## Evidence

- Bundle: <https://clawx.click/evidence/e402r-cross-host-epochs-2026-11-26/>
- Auditor: `verify_e402r_offline.py`
- Generated: 2026-11-26T20:17:39Z
