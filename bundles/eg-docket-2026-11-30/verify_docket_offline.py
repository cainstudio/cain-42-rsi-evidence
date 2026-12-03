#!/usr/bin/env python3
"""DOCKET verifier (stdlib only). Recomputes the summary from the rows and checks the manifest."""
import base64, hashlib, json, sys
from pathlib import Path

ok = 0; fail = []
def check(c, l):
    global ok
    if c: ok += 1
    else: fail.append(l)

def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
rep = json.loads((root / "DOCKET_REPORT.json").read_text())
man = json.loads((root / "MANIFEST.json").read_text())

files = {}
for n, h in man["files"].items():
    p = root / n
    check(p.is_file(), f"missing {n}")
    if p.is_file():
        files[n] = hashlib.sha256(p.read_bytes()).hexdigest()
        check(files[n] == h, f"hash {n}")
merkle = hashlib.sha256(canon(files)).hexdigest()
check(merkle == man["merkle_root"], "merkle")
check((root / "MERKLE_ROOT.txt").read_text().strip() == merkle, "MERKLE_ROOT.txt")

rows = rep["rows"]
s = rep["summary"]
check(len(rows) == 15, "fifteen rows")
check(s["squares"] == len(rows), "summary squares")
check(s["verifiers_exit_zero"] == sum(1 for r in rows if r["exit"] == 0), "summary exit zero")
check(s["checks_total"] == sum(r["checks"] or 0 for r in rows), "summary checks")
check(s["seals_allowed"] == sum(1 for r in rows if r["seal_verdict"] == "ALLOWED"), "summary seals")
check(s["seal_signatures_valid"] == sum(1 for r in rows if r["seal_signature_valid"]), "summary signatures")
check(s["manifest_files_total"] == sum(r["manifest_files"] or 0 for r in rows), "summary manifest files")
check(all(r["seal"] and r["seal"].startswith("OMEGA-") for r in rows), "every row sealed")
check(all(r["verifier"] for r in rows), "every row names a verifier")
check(rep["status_line"] == "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL", "status line")

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    sig = json.loads((root / "DOCKET_SIGNATURE.json").read_text())
    Ed25519PublicKey.from_public_bytes(base64.b64decode(sig["public_key_b64"])).verify(
        base64.b64decode(sig["signature_b64"]), bytes.fromhex(sig["merkle_root"]))
    check(sig["merkle_root"] == merkle, "signature binds merkle")
except ImportError:
    pass

print(f"docket verifier: {ok} passed, {len(fail)} failed")
for f in fail: print("  FAIL:", f)
print(f"{s['verifiers_exit_zero']}/{s['squares']} verifiers exit 0, {s['checks_total']} checks, "
      f"{s['seal_signatures_valid']}/{s['squares']} seal signatures valid")
sys.exit(0 if not fail else 1)
