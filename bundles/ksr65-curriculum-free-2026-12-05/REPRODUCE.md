# Reproduce KSR-65

Status: AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL · LEVEL E: NOT ESTABLISHED

```bash
cd /root/cain-studio-platform
python3 scripts/ksr65/run.py --final
python3 scripts/ksr65/analyze.py
python3 scripts/ksr65/evaluator_independent.py
python3 artifacts/ksr65/verify_offline.py
```

The final run reads the frozen `artifacts/ksr65/salts.json` and `KSR65_PREREGISTRATION.json`. The pilot is `python3 scripts/ksr65/run.py --pilot` and is not evidence.

Files: raw JSON, prereg, salts, paired stats, factorial ablations, per-rung contributions, failure memory, composition engine, new primitives, gates, independent evaluation, manifest and Merkle root.

The independent evaluator re-implements the world stream, reward table and oracle, and re-computes the primary paired contrast. It does not independently reproduce the full CHAIN policy; external reproduction remains 0 (G11 BLOCKED).
