#!/usr/bin/env python3
"""Clean-copy external reproduction runner for CAIN-42 KSR-8."""
import subprocess, sys
from pathlib import Path
root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
v = root / 'verify_ksr8_offline.py'
if not v.exists():
    v = Path(__file__).resolve().parent / 'KSR8_OFFLINE_VERIFIER' / 'verify_ksr8_offline.py'
rc1 = subprocess.run([sys.executable, '-I', str(v), str(root)]).returncode
rc2 = subprocess.run([sys.executable, '-I', str(v), str(root), '--tamper']).returncode
sys.exit(0 if rc1 == 0 and rc2 == 0 else 1)
