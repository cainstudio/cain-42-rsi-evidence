# Replicate KSR-70

```bash
cd /root/cain-studio-platform
python3 scripts/ksr70/recover.py
python3 scripts/ksr70/build.py
python3 artifacts/ksr70/verify_offline.py
```

The recovery uses fresh KSR-70 seeds and the KSR-69 A1-A6 gates. External reproduction: see external_reproduction/.
