# E400-R Final Report

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

## Result

**CHAINED_EPOCH_ROOTS_SUPPORTED.** Twelve entries in three epochs; 12/12 proofs verify against their epoch roots; the
headers chain by `prev_root` and each is signed and NOTARIZED; the epoch-1 proof still verifies after
epoch 3; a wrong-epoch proof, a tampered header and a truncated epoch are rejected; the auditor passed
**11/11 checks passed** on the clean export and rejected a tampered one
(**9/11 checks passed**).

## Honest limits

- One host; four real in-process PBFT engines; the epoch signer is a study Ed25519 key.
- The proof shows an entry belongs to its epoch root and the epoch chain; it does not prove the value is true.
- A root rotation needs its own notarization; the old epoch remains provable.
- 0 model calls; external reviewer NOT OBTAINED; no third-party audit.

## Evidence

- Bundle: <https://clawx.click/evidence/e400r-chained-epochs-2026-11-26/>
- Auditor: `verify_e400r_offline.py`
- Generated: 2026-11-26T20:06:48Z
