#!/usr/bin/env python3
"""Independent zero-dependency reproduction check for KSR-11 bundle."""
import json, subprocess, sys
from pathlib import Path

bundle = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
verifier = bundle / "verify_ksr11_offline.py"
expected = json.loads((bundle / "KSR11_EXTERNAL_REPRODUCTION_PACKAGE" / "EXPECTED.json").read_text())
cp = subprocess.run([sys.executable, "-I", str(verifier), str(bundle)], capture_output=True, text=True)
print(cp.stdout)
if cp.returncode != 0:
    print(cp.stderr, file=sys.stderr)
    raise SystemExit(cp.returncode)
rep = json.loads((bundle / "KSR11_REPORT.json").read_text())
assert rep["preregistration_hash"] == expected["preregistration_hash"], "preregistration hash mismatch"
assert rep["hypotheses_summary"]["supported"] == expected["hypotheses_supported"], "supported count mismatch"
print("KSR11_EXTERNAL_REPRO_CHECK_PASSED")
