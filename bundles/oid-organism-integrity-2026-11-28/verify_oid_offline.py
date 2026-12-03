#!/usr/bin/env python3
"""OID standalone record check: manifest, file hashes, and the eight clean-copy results."""
from __future__ import annotations
import hashlib, json, re, sys
from pathlib import Path


def sha(b): return hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def merkle(paths):
    l = sorted(sha(p.read_bytes()) for p in paths)
    while len(l) > 1:
        if len(l) % 2: l.append(l[-1])
        l = [sha((l[i] + l[i + 1]).encode()) for i in range(0, len(l), 2)]
    return l[0] if l else sha(b"")


def main():
    d = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    checks = []; fails = []
    def ok(n, c):
        checks.append(n)
        if not c: fails.append(n)
    man = json.loads((d / "OID_MANIFEST.json").read_text())
    rep = json.loads((d / "OID_RUN_REPORT.json").read_text())
    ok("schema", man.get("schema") == "cain42.oid.manifest.v1")
    from cryptography.hazmat.primitives import serialization
    pub = serialization.load_pem_public_key((d / "OID_PUBKEY.pem").read_bytes())
    body = {k: v for k, v in man.items() if k != "signature"}
    try:
        pub.verify(bytes.fromhex(man["signature"]), canon(body)); ok("signature", True)
    except Exception:
        ok("signature", False)
    bad = [n for n, h in man["files"].items() if not (d / n).exists() or sha((d / n).read_bytes()) != h]
    ok("file hashes", not bad)
    ok("merkle", merkle([d / n for n in man["files"]]) == man["merkle_root"])
    ok("status line", rep.get("status") == "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    ok("all pass", rep.get("all_pass") is True)
    ok("count", rep.get("passed") == len(rep.get("cases", [])) and rep.get("total") == len(rep.get("cases", [])))
    ok("verdict", rep.get("verdict") == "ORGANISM_INTEGRITY_DOCKET_VERIFIED")
    ok("external review", rep.get("external_review") == "NOT_OBTAINED")
    cases = rep.get("cases", [])
    ok("eight cases", len(cases) == 8)
    for c in cases:
        tag = c.get("evolution") or c.get("bundle", "?")
        ok(f"{tag} returncode", c.get("returncode") == 0)
        ok(f"{tag} merkle", c.get("merkle_match") is True)
        ok(f"{tag} tamper", c.get("tamper_rejected") is True)
        ok(f"{tag} pass", c.get("pass") is True)
        ok(f"{tag} seal", bool(re.fullmatch(r"OMEGA-\d{9}", str(c.get("seal", "")))))
        ok(f"{tag} root", bool(re.fullmatch(r"[0-9a-f]{64}", str(c.get("merkle_root", "")))))
    print(f"{len(checks) - len(fails)}/{len(checks)} checks passed")
    if fails:
        print("FAILED:", fails[:10])
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
