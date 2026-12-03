#!/usr/bin/env python3
"""Clean-copy reproduction: copy the KSR-7 bundle to a temp dir and run its own verifier with python3 -I.

This is record-level reproduction by the bundle's own verifier. It is NOT an external review.
"""
import json, shutil, subprocess, sys, tempfile
from pathlib import Path

bundle = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "bundle"
with tempfile.TemporaryDirectory() as td:
    dst = Path(td) / "bundle"
    shutil.copytree(bundle, dst)
    p = subprocess.run([sys.executable, "-I", str(dst / "KSR7_OFFLINE_VERIFIER" / "verify_ksr7_offline.py"), str(dst)],
                       capture_output=True, text=True)
    print(p.stdout or p.stderr)
    out = {"clean_copy": True, "exit": p.returncode, "result": (p.stdout or p.stderr).strip().splitlines()[-1],
           "external_review": "NOT_OBTAINED"}
    print(json.dumps(out, indent=1))
    raise SystemExit(p.returncode)
