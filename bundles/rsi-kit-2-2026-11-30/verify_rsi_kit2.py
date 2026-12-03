#!/usr/bin/env python3
"""RSI-KIT-2 — re-verify eight RSI evidence bundles from clean copies.

Imports only the standard library. For each bundle:
  * copy it to a fresh temporary directory
  * run its own standalone verifier with `python3 -I`
  * check the seal is ALLOWED and its Merkle root matches the bundle's MERKLE_ROOT.txt
  * print a typed PASS/FAIL report and a JSON document

This is record-level reproduction by the same team, not an independent external review.

  python3 reproduce2.py [--repo ROOT] [--json OUT]
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

RECORDS = [
    {"id": "RSD-1", "bundle": "rsd-rsi-decidability-2026-11-30", "verifier": "verify_rsd_offline.py"},
    {"id": "SIA-1", "bundle": "sia-1-adaptive-allocation-2026-11-30", "verifier": "verify_sia_offline.py"},
    {"id": "SIA-2", "bundle": "sia2-sparse-discovery-2026-11-30", "verifier": "verify_sia2_offline.py"},
    {"id": "SIA-3", "bundle": "sia3-discovery-cost-2026-11-30", "verifier": "verify_sia3_offline.py"},
    {"id": "SIA-4", "bundle": "sia4-regime-transfer-2026-11-30", "verifier": "verify_sia4_offline.py"},
    {"id": "SIA-7C", "bundle": "sia7c-contrast-shock-2026-11-30", "verifier": "verify_sia7c_offline.py"},
    {"id": "SIA-8C", "bundle": "sia8c-sparse-contrast-2026-11-30", "verifier": "verify_sia8c_offline.py"},
    {"id": "SIA-9C", "bundle": "sia9c-rotating-contrast-2026-11-30", "verifier": "verify_sia9c_offline.py"},
]


def find_repo(start: Path) -> Path:
    for p in [start, *start.parents]:
        if (p / "clawx-site/evidence/omega-publication-seals/INDEX.json").exists():
            return p
    raise SystemExit("could not find the repository root (clawx-site/evidence)")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("path", nargs="?", default=None, help="bundle dir (ignored; accepted for the OMEGA sealer)")
    ap.add_argument("--repo", default=None)
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    start = Path(a.repo or a.path) if (a.repo or a.path) else Path(__file__).resolve()
    root = find_repo(Path(start).resolve())
    ev = root / "clawx-site/evidence"
    idx = json.loads((ev / "omega-publication-seals/INDEX.json").read_text())["seals"]
    out, ok = [], True
    for rec in RECORDS:
        src = ev / rec["bundle"]
        s = idx.get(rec["bundle"], {})
        row = {"id": rec["id"], "bundle": rec["bundle"], "seal": s.get("seal_label"),
               "seal_verdict": s.get("verdict"), "seal_root": s.get("merkle_root")}
        with tempfile.TemporaryDirectory() as td:
            dst = Path(td) / "b"
            shutil.copytree(src, dst)
            local = (dst / "MERKLE_ROOT.txt").read_text().strip() if (dst / "MERKLE_ROOT.txt").exists() else None
            row["bundle_root"] = local
            row["root_matches"] = bool(local and s.get("merkle_root") == local)
            p = subprocess.run([sys.executable, "-I", str(dst / rec["verifier"]), str(dst)],
                               capture_output=True, text=True)
            row["verifier_exit"] = p.returncode
            try:
                body = json.loads(p.stdout)
                row["verifier_failed"] = body.get("failed", [])
                row["verifier_checks"] = body.get("checks")
            except Exception:
                row["verifier_failed"] = ["NO_JSON"]
                row["verifier_checks"] = None
        row["ok"] = bool(row["seal_verdict"] == "ALLOWED" and row["root_matches"]
                         and row["verifier_exit"] == 0 and not row["verifier_failed"])
        ok = ok and row["ok"]
        out.append(row)
        print(f"{'PASS' if row['ok'] else 'FAIL'}  {rec['id']:6}  {row['seal']}  "
              f"root={row['root_matches']}  verifier={row['verifier_exit']}  failed={row['verifier_failed']}")
    doc = {"schema": "cain42.rsi.reviewer-kit.v2",
           "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "records": out, "passed": sum(1 for r in out if r["ok"]), "total": len(out),
           "all_ok": ok,
           "note": ("record-level reproduction by the same team, not an independent external review; "
                    "the verifier of each bundle imports no CAIN code")}
    if a.json:
        Path(a.json).write_text(json.dumps(doc, indent=1))
    print(json.dumps({"passed": doc["passed"], "total": doc["total"], "all_ok": ok}))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
