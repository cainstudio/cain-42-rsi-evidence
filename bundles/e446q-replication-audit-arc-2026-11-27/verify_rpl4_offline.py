#!/usr/bin/env python3
"""RPL-4 standalone record check: manifest, file hashes, the four clean-copy results."""
from __future__ import annotations
import hashlib, json, re, sys
from pathlib import Path

def sha(b): return hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def merkle(paths):
    l=sorted(sha(p.read_bytes()) for p in paths)
    while len(l)>1:
        if len(l)%2: l.append(l[-1])
        l=[sha((l[i]+l[i+1]).encode()) for i in range(0,len(l),2)]
    return l[0] if l else sha(b"")

def main():
    d=Path(sys.argv[1] if len(sys.argv)>1 else ".").resolve()
    checks=[]; fails=[]
    def ok(n,c):
        checks.append(n)
        if not c: fails.append(n)
    man=json.loads((d/"RPL4_MANIFEST.json").read_text())
    rep=json.loads((d/"RPL4_RUN_REPORT.json").read_text())
    ok("schema", man.get("schema")=="cain42.rpl4.manifest.v1")
    from cryptography.hazmat.primitives import serialization
    pub=serialization.load_pem_public_key((d/"RPL4_PUBKEY.pem").read_bytes())
    body={k:v for k,v in man.items() if k!="signature"}
    try:
        pub.verify(bytes.fromhex(man["signature"]), canon(body)); ok("signature", True)
    except Exception: ok("signature", False)
    bad=[n for n,h in man["files"].items() if not (d/n).exists() or sha((d/n).read_bytes())!=h]
    ok("file hashes", not bad)
    ok("merkle", merkle([d/n for n in man["files"]])==man["merkle_root"])
    ok("all pass", rep.get("all_pass") is True and rep.get("passed")==4 and rep.get("total")==4)
    ok("verdict", rep.get("verdict")=="CLEAN_COPY_REPLICATION_VERIFIED")
    ok("cases", len(rep.get("cases",[]))==4)
    for c in rep.get("cases",[]):
        ok(f"{c.get('evolution')} pass", c.get("pass") is True and c.get("returncode")==0)
        ok(f"{c.get('evolution')} last", str(c.get("verifier_last","")).startswith("VALID"))
        ok(f"{c.get('evolution')} root", bool(re.fullmatch(r"[0-9a-f]{64}", c.get("merkle_root",""))))
        ok(f"{c.get('evolution')} verifier hash", bool(re.fullmatch(r"[0-9a-f]{64}", c.get("verifier_sha256",""))))
    print(f"RPL-4 auditor: {len(checks)-len(fails)}/{len(checks)} checks passed")
    if fails:
        print("FAILED:", fails); return 1
    print("VALID CLEAN_COPY_REPLICATION_VERIFIED")
    return 0
if __name__=="__main__": raise SystemExit(main())
