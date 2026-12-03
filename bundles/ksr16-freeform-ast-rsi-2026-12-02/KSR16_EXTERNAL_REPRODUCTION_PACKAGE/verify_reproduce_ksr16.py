#!/usr/bin/env python3
import json, subprocess, sys
from pathlib import Path
bundle = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
cp = subprocess.run([sys.executable, '-I', str(bundle / 'verify_ksr16_offline.py'), str(bundle)], capture_output=True, text=True)
print(cp.stdout)
if cp.returncode != 0:
    print(cp.stderr, file=sys.stderr); raise SystemExit(cp.returncode)
exp = json.loads((bundle / 'KSR16_EXTERNAL_REPRODUCTION_PACKAGE' / 'EXPECTED.json').read_text())
rep = json.loads((bundle / 'KSR16_REPORT.json').read_text())
assert rep['preregistration_hash'] == exp['preregistration_hash'] and rep['hypotheses_summary']['supported'] == exp['hypotheses_supported']
print('KSR16_EXTERNAL_REPRO_CHECK_PASSED')
