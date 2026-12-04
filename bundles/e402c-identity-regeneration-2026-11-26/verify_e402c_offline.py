#!/usr/bin/env python3
"""Standalone verifier for E402-C. Imports no CAIN code.

    python3 verify_e402c_offline.py [bundle_dir]
"""
from __future__ import annotations

import base64
import hashlib
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


def canon(o) -> bytes:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def main() -> int:
    b = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    rep = json.loads((b / "E402C_RUN_REPORT.json").read_text())
    man = json.loads((b / "E402C_MANIFEST.json").read_text())
    sig = base64.b64decode(man.pop("signature_b64"))
    pub = Ed25519PublicKey.from_public_bytes(base64.b64decode(man["public_key_b64"]))
    checks = []
    try:
        pub.verify(sig, canon(man)); checks.append(("manifest signature", True))
    except Exception:
        checks.append(("manifest signature", False))
    checks.append(("report sha256", hashlib.sha256(canon(rep)).hexdigest() == man["report_sha256"]))
    checks.append(("cycle count", len(rep["rows"]) == rep["cycles"] >= 3))
    checks.append(("control detects legacy revert", bool(rep["control"]["legacy_map_reintroduces_old_name"])))
    all_ok = True
    for row in rep["rows"]:
        c = row["cycle"]
        checks.append((f"cycle {c} old names", row["old_count"] == 0 and not row["old_pages"]))
        checks.append((f"cycle {c} homepages", row["homepages_ok"] == 4))
        checks.append((f"cycle {c} scripts rc", all(r.get("rc") == 0 for r in row["runs"])))
        all_ok = all_ok and row["old_count"] == 0 and row["homepages_ok"] == 4 and all(r.get("rc") == 0 for r in row["runs"])
    want = "IDENTITY_REGENERATION_STABLE" if all_ok and rep["control"]["legacy_map_reintroduces_old_name"] else "REGRESSION_FOUND"
    checks.append(("verdict", rep["verdict"] == want == man["verdict"]))
    passed = sum(1 for _, ok in checks if ok)
    for n, ok in checks:
        if not ok:
            print("FAIL", n)
    print(f"PASS {passed}/{len(checks)}")
    print(f"VERDICT {rep['verdict']} · cycles {rep['cycles']} · old names {sum(r['old_count'] for r in rep['rows'])}")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
