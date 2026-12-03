#!/usr/bin/env python3
"""Offline check of the E155 preregistration record (stdlib only): file hashes, Merkle root, preregistration hash."""
import hashlib, json, sys
from pathlib import Path
B = Path(sys.argv[1] if len(sys.argv) > 1 else "."); sha = lambda b: hashlib.sha256(b).hexdigest(); C = []
def check(n, ok, d=""):
    C.append(ok); print(("PASS " if ok else "FAIL ") + n + (f"  [{d}]" if d else ""))
man = json.loads((B / "MANIFEST.json").read_text())
check("every file present with matching SHA-256", all(sha((B / f).read_bytes()) == h for f, h in man["files"].items()), f"{len(man['files'])} files")
L = [bytes.fromhex(sha((f + ":" + man["files"][f]).encode())) for f in sorted(man["files"])]
while len(L) > 1:
    L = [hashlib.sha256(L[i] + (L[i + 1] if i + 1 < len(L) else L[i])).digest() for i in range(0, len(L), 2)]
check("Merkle root recomputes", L[0].hex() == man["merkle_root"] == (B / "MERKLE_ROOT.txt").read_text().strip())
pre = json.loads((B / "E155_PREREGISTRATION.json").read_text())
check("preregistration hash recomputes", sha(json.dumps({k: v for k, v in pre.items() if k != "preregistration_hash"}, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()) == pre["preregistration_hash"], pre["preregistration_hash"][:16])
st = json.loads((B / "e155-prereg.json").read_text())
check("record matches preregistration hash and name rule", st["preregistration_hash"] == pre["preregistration_hash"] and st["name_rule"] == pre["NAME_RULE"])
check("status is PREREGISTERED (no result claimed)", st["status_of_experiment"] == "PREREGISTERED_NOT_STARTED" and st["status"] == {"AGI": "NOT ESTABLISHED", "RSI": "EXPERIMENTAL"})
print(f"{sum(C)}/{len(C)} checks passed"); sys.exit(0 if all(C) else 1)
