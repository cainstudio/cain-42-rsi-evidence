#!/usr/bin/env python3
"""Standalone verifier for the ACE-3 bundle. Imports no CAIN code."""
import hashlib, json, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
C = lambda o: json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def main(argv):
    d = Path(argv[1]) if len(argv) > 1 else Path(".")
    f, chk = [], []
    def ok(n, c, x=""):
        chk.append({"check": n, "ok": bool(c), "detail": x})
        if not c: f.append(n)
    man = json.loads((d / "MANIFEST.json").read_text())
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey"])).verify(
            bytes.fromhex(man["signature"]), C(body)); ok("manifest signature", True)
    except Exception as e:
        ok("manifest signature", False, repr(e))
    leaves = [hashlib.sha256((d / x["path"]).read_bytes()).hexdigest() for x in man["files"]]
    for x, h in zip(man["files"], leaves):
        ok("file " + x["path"], h == x["sha256"])
    root = hashlib.sha256("".join(sorted(leaves)).encode()).hexdigest()
    ok("merkle root", root == man["merkle_root"], root)
    ok("merkle root file", (d / "MERKLE_ROOT.txt").read_text().strip() == man["merkle_root"])
    ok("status line", man["status"] == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    pre = json.loads((d / "ACE3_PREREGISTRATION.json").read_text())
    run = json.loads((d / "ACE3_RUN.json").read_text())
    ok("arms", pre["arms"] == ["EXACT", "SPLIT", "ENSEMBLE", "SPLIT_MAJORITY"])
    ok("both salts", set(run["means"]) == set(pre["salt_commitments"]))
    ok("no model calls", run.get("model_calls", 0) == 0)
    ok("unsealed at write", run["status"] == "COMPLETED_UNSEALED")
    for s, m in run["means"].items():
        best = max(m["EXACT"], m["SPLIT"])
        ok(f"{s} H1", (m["SPLIT_MAJORITY"] >= best + 0.10) == run["H1"][s], f"{m}")
        ok(f"{s} H2", (m["SPLIT_MAJORITY"] >= m["ENSEMBLE"] + 0.10) == run["H2"][s])
        ok(f"{s} sum", abs(sum(m.values()) - round(sum(m.values()), 6)) < 1e-9)
    ok("verdict", run["verdict"] == ("SUPPORTED" if all(run["H1"].values()) and all(run["H2"].values()) else "NOT_SUPPORTED"))
    ok("external review not claimed", man.get("external_review") == "NOT_OBTAINED")
    ok("no engine source", not any(x["path"].endswith(("mechanisms.py", "domain.py", "meta2.py")) for x in man["files"]))
    print(json.dumps({"checks": len(chk), "passed": len(chk) - len(f), "failed": f,
                      "verdict": "PASS" if not f else "FAIL"}, indent=1))
    return 0 if not f else 1
if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
