# Reproduce E157

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL.**

## Verify this bundle offline

```
python3 -I verify_e157_offline.py .
```

The verifier imports no CAIN code (`hashlib`, `json`, `math`, `re`, `pathlib`, `cryptography` only). It checks every file hash, the Merkle root, the Ed25519 signature, the preregistration hash, the salt commitment, the primary statistics (recomputed from raw rows), the lineage, the 24 gates, the security counts and the claim audit.

## Re-run the confirmatory experiment

The committed salt is revealed in `SEALED_SALT_REVEALED.txt`; the run used it only after the preregistration was frozen. From the repository root:

```
PYTHONPATH=. python3 scripts/evolution157/run_all.py --only B,D,unseen,retention,transfer,collective,director,meta,public,replication
PYTHONPATH=. python3 scripts/evolution157/security_report.py   # if not already present
PYTHONPATH=. python3 scripts/evolution157/reports.py
```

`run_all.py` reads `artifacts/e157/_sealed_salt.txt`, whose SHA-256 must equal the preregistration commitment. Restoring that file from `SEALED_SALT_REVEALED.txt` is sufficient.

## Environment

- Python 3.14, numpy 2.5.3, scipy 1.18.1, scikit-learn 1.9.1, cryptography.
- One 8-core CPU host, no GPU. The research loop makes **zero model calls**.
- Anthropic calls are only the Research Director memo, the operator prior and the adversarial review; ledger in `anthropic_request_ledger.jsonl`.

## Expected numbers

- Primary G1 vs G0 paired difference and its interval are in `E157_RESULTS.json` and recomputed by the verifier.
- Exact elapsed time varies with load; the reported wall times are the measured values, not a guarantee.

## Predecessors

E155 and E156 were running when E157 executed; this bundle cites **no** E155/E156 result. E150's compute headline carries the E150_ERRATA correction. See `FORENSIC_BASELINE.md` and `evidence_reconciliation.json`.
