#!/usr/bin/env python3
"""Standalone verifier for E400-C. Imports no CAIN code.

    python3 verify_e400c_offline.py [bundle_dir]

Re-verifies the Ed25519 manifest, the report hash, every recorded check against
the recorded facts, and the verdict. Record-level: it does not re-fetch the web.
"""
from __future__ import annotations

import base64
import hashlib
import json
import re
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


def canon(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def count(text: str, pattern: str, flags: int = 0) -> int:
    return len(re.findall(pattern, text, flags))


def checks_for(f: dict) -> dict:
    return {
        "http_200": f["http_status"] == 200,
        "identity_present": f["identity"] >= 1,
        "status_line_present": f["status_agi"] >= 1 and f["status_rsi"] >= 1,
        "scope_qualifier_present": f["q_e155"] >= 1 and f["q_e356"] >= 1,
        "old_name_absent": f["old_research"] == 0,
        "short_name_absent": f["short_organism"] == 0,
        "no_court_admissible": f["court"] == 0,
        "no_certification_claim": f["soc2_cert"] == 0 and f["iso_cert"] == 0 and f["slsa"] == 0,
        "no_production_ready": f["prod_ready"] == 0,
        "no_agi_achieved": f["agi_achieved"] == 0 and f["agi_cert"] == 0,
        "portal_present": f["portal"] >= 1,
    }


def main() -> int:
    b = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    report = json.loads((b / "E400C_RUN_REPORT.json").read_text(encoding="utf-8"))
    manifest = json.loads((b / "E400C_MANIFEST.json").read_text(encoding="utf-8"))
    sig = base64.b64decode(manifest.pop("signature_b64"))
    pub = Ed25519PublicKey.from_public_bytes(base64.b64decode(manifest["public_key_b64"]))
    checks = []
    try:
        pub.verify(sig, canon(manifest))
        checks.append(("manifest signature", True))
    except Exception:
        checks.append(("manifest signature", False))
    checks.append(("report sha256", hashlib.sha256(canon(report)).hexdigest() == manifest["report_sha256"]))
    checks.append(("sample count", len(report["rows"]) == manifest["samples"]))
    checks.append(("surface count", len(report["surfaces"]) == manifest["surfaces"]))
    all_pass = True
    for row in report["rows"]:
        for sid, s in row["surfaces"].items():
            f = s.get("facts")
            if not f:
                checks.append((f"row {sid} fetch", False)); all_pass = False; continue
            recomputed = checks_for(f)
            for name, val in s["checks"].items():
                ok = bool(val) == bool(recomputed.get(name))
                checks.append((f"{sid}:{name}", ok))
                all_pass = all_pass and ok and bool(val)
    verdict_ok = report["verdict"] == ("CREDIBILITY_ATTESTED" if all_pass and not report["failed"] else "NOT_ATTESTED")
    checks.append(("verdict", verdict_ok))
    passed = sum(1 for _, ok in checks if ok)
    for name, ok in checks:
        if not ok:
            print(f"FAIL {name}")
    print(f"PASS {passed}/{len(checks)}")
    print(f"VERDICT {report['verdict']} · samples {report['samples']} · surfaces {len(report['surfaces'])}")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
