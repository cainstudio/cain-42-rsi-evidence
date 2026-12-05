# Replicate KSR-69

```bash
cd /root/cain-studio-platform
python3 scripts/ksr69/build.py
python3 artifacts/ksr69/verify_offline.py
```

The build reads the canonical KSR-68 public package and the KSR-68 strict RPR evidence. It does not rewrite KSR-68. External reproduction: see `external_reproduction/README.md`.
