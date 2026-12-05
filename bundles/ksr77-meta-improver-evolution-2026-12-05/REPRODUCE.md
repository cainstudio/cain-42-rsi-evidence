# Reproducing KSR-77

```bash
# 1. confirmatory run (writes summary_confirm.json / rows_confirm.jsonl)
python3 scripts/ksr77/meta_improver.py --confirm

# 2. exploratory headroom diagnostic (separate seeds)
python3 scripts/ksr77/headroom.py

# 3. rebuild the evidence package and Merkle root
python3 scripts/ksr77/build.py

# 4. verify offline (standard library only, no network)
python3 artifacts/ksr77/verify_offline.py
```

Frozen method SHA-256: `e8c8baa38b5bf8d56be48cdc558b495e631ce0bd36b2e8440270c65a75d46352`
Prereg SHA-256: `8869a11de388c63833aa792c5ccf7019ee14a7b131dac44e9ca5945954c806ee`
