# CAIN-42 RSI — Reproduction Guide (KSR-20)

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED · EXTERNAL REPRODUCTION: PENDING**

## What is frozen

- `artifacts/ksr20/KSR20_FREEZE.json` — SHA-256 of every engine file.
- `artifacts/ksr20/KSR20_PREREGISTRATION.json` — 16 hypotheses, statistics, stopping rules.
- Two salts: `ksr20-confirm-a`, `ksr20-confirm-b` (never used in design or pilot).

## Exact commands (from the repository root)

```bash
python3 -m cain.ksr20.prereg
python3 -m cain.ksr20.run --salt ksr20-confirm-a --worlds 48 --procs 8 --llm-genome shared,4,2 --out artifacts/ksr20/KSR20_ROWS_A.json
python3 -m cain.ksr20.run --salt ksr20-confirm-b --worlds 48 --procs 8 --llm-genome shared,4,2 --out artifacts/ksr20/KSR20_ROWS_B.json
python3 -m cain.ksr20.evaluate artifacts/ksr20/KSR20_ROWS_A.json artifacts/ksr20/KSR20_EVAL_A.json
python3 -m cain.ksr20.evaluate artifacts/ksr20/KSR20_ROWS_B.json artifacts/ksr20/KSR20_EVAL_B.json
python3 -m cain.ksr20.analyze
python3 -m cain.ksr20.paper
python3 artifacts/ksr20/KSR20_OFFLINE_VERIFIER
```

## Expected output

- Each run writes 48 worlds; the evaluator reports 528 arm-world checks per salt,
  0 capability mismatches, 0 sealed/dev overlap, 0 duplicate libraries, null capability 0.0.
- `analyze` writes verdict `DIAGNOSIS_IMPROVER_SUPPORTED_META_SELECTION_NOT`, 13/16 supported.
- The offline verifier exits 0 and prints `KSR20 VERIFIED`.

## What is not reproduced

- The deterministic run reproduces on one host in about 6 minutes. It is **not** an independent
  implementation, and the same team runs it. External review is pending (0 attestations).

## Attestation

`repro/ATTESTATION_TEMPLATE.json` is a `cain42.external-review.v1` template. Sign it with your
own Ed25519 key and return it with the public key. A FAIL is published as readily as a PASS.
