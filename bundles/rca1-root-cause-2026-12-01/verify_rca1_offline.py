#!/usr/bin/env python3
"""Standalone verifier for RCA-1. Imports no CAIN code."""
import hashlib, json, sys
from pathlib import Path

def sha(b): return hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()

def merkle(fs):
    lv = sorted(sha(p.read_bytes()) for p in fs)
    while len(lv) > 1:
        if len(lv) % 2: lv.append(lv[-1])
        lv = [sha((lv[i] + lv[i + 1]).encode()) for i in range(0, len(lv), 2)]
    return lv[0] if lv else sha(b"")

def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    checks, bad = [], []
    def c(n, ok):
        checks.append(n)
        if not ok: bad.append(n)
    rep = json.loads((d / "RCA1_RUN_REPORT.json").read_text())
    cit = json.loads((d / "RCA1_CITATIONS.json").read_text())
    idx = json.loads((d / "SEAL_INDEX.json").read_text())["seals"]
    cs = rep["causes"]
    c("nine causes", len(cs) == 9)
    c("ranks 1..9", [x["rank"] for x in cs] == list(range(1, 10)))
    c("every cause sealed", all(x["evidence"]["bundle"] in idx for x in cs))
    c("every seal allowed", all((idx[x["evidence"]["bundle"]].get("verdict") == "ALLOWED") for x in cs))
    c("citations match", all(cit[x["evidence"]["bundle"]]["seal"] == x["evidence"]["seal"] for x in cs))
    c("headline present", bool(rep.get("headline")))
    c("verdict", rep["verdict"] == "PLATEAU_DIAGNOSED")
    c("status line", rep["status"] == "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED")
    c("no model calls", rep["model_calls"] == 0)
    c("blockers", len(rep["blockers"]) >= 3)
    man = json.loads((d / "MANIFEST.json").read_text())
    fs = sorted(p for p in d.iterdir() if p.is_file() and p.name not in
                ("MANIFEST.json", "MERKLE_ROOT.txt", "VERIFICATION_RESULTS.json", "TAMPER_RESULTS.json"))
    h = {p.name: sha(p.read_bytes()) for p in fs}
    c("manifest file set", set(h) == set(man["files"]))
    c("manifest hashes", h == man["files"])
    c("merkle", merkle(fs) == man["merkle_root"])
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        b = {k: v for k, v in man.items() if k != "signature"}
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(
            bytes.fromhex(man["signature"]), canon(b))
        ok = True
    except Exception:
        ok = False
    c("signature", ok)
    out = {"checks": len(checks), "passed": len(checks) - len(bad), "failed": bad, "verdict": rep["verdict"]}
    (d / "VERIFICATION_RESULTS.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0 if not bad else 1

if __name__ == "__main__":
    raise SystemExit(main())
