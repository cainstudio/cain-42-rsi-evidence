#!/usr/bin/env python3
"""Independent zero-dependency reproduction check for KSR-15 Unified Frontier RSI bundle."""
import json, subprocess, sys
from pathlib import Path
bundle = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
cp = subprocess.run([sys.executable, "-I", str(bundle / "verify_ksr15_offline.py"), str(bundle)], capture_output=True, text=True)
print(cp.stdout)
if cp.returncode != 0:
    print(cp.stderr, file=sys.stderr); raise SystemExit(cp.returncode)
exp = json.loads((bundle / "KSR15_EXTERNAL_REPRODUCTION_PACKAGE" / "EXPECTED.json").read_text())
rep = json.loads((bundle / "KSR15_REPORT.json").read_text())
assert rep["preregistration_hash"] == exp["preregistration_hash"]
assert rep["hypotheses_summary"]["supported"] == exp["hypotheses_supported"]
print("KSR15_EXTERNAL_REPRO_CHECK_PASSED")
