# Replicate KSR-68

```bash
cd /root/cain-studio-platform
python3 scripts/ksr68/make_baseline.py
python3 scripts/ksr68/run.py --final
python3 scripts/ksr68/analyze.py
python3 artifacts/ksr68/verify_offline.py
```

The baseline is the KSR-65 best validated non-composed generation. Rung salts are fresh and committed before the run. A rung is earned only under A1-A6.
