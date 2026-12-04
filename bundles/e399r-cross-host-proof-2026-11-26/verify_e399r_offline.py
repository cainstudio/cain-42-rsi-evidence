#!/usr/bin/env python3
"""E399-R auditor: verify the remote host alone against a quorum-committed root."""
import hashlib, json, sys
from pathlib import Path
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def leaf(h): return sha(("leaf|" + h).encode())
def node(l, r): return sha(("node|" + l + r).encode())
def root(hs):
    l=[leaf(h) for h in hs]
    if not l: return sha(b"")
    while len(l)>1:
        l=[node(l[i],l[i+1]) if i+1<len(l) else l[i] for i in range(0,len(l),2)]
    return l[0]
def verify(h,path,r):
    x=leaf(h)
    for side,s in path: x=node(s,x) if side=="L" else node(x,s)
    return x==r
def base(e):
    return {"schema":"cain42.memory.entry.v7","seq":int(e["seq"]),"tenant":e["tenant"],
            "agent":e["agent"],"key":e["key"],"value":e["value"],"prev":e["prev"],
            "created_at":float(e["created_at"])}

def main() -> int:
    d=Path(sys.argv[1] if len(sys.argv)>1 else ".").resolve()
    for cand in (d, Path(__file__).resolve().parent, Path(__file__).resolve().parents[3]/"scripts"/"cain42_bft"):
        if (Path(cand)/"verify_qaas_receipt.py").exists(): sys.path.insert(0,str(cand)); break
    import verify_qaas_receipt as V
    exp=json.loads((d/"EXPORT.json").read_text()); mem=json.loads((d/"MEMBERSHIP.json").read_text())
    checks=[]
    def ck(n,ok): checks.append((n,bool(ok)))
    ck("schema",exp.get("schema")=="cain42.e399r.export.v1")
    ck("remote source",exp.get("source_host")=="root@45.76.169.191")
    seqs=[e["seq"] for e in exp["entries"]]
    ck("four entries",seqs==[1,2,3,4])
    prev=""; broken=0; sigs=0
    for e in exp["entries"]:
        pub=exp["agents"].get(e["agent"]); payload=canon(base(e))
        ok=e["prev"]==prev and bool(pub) and sha(payload+bytes.fromhex(e["sig"]))==e["entry_hash"]
        if ok:
            try:
                Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub)).verify(bytes.fromhex(e["sig"]),payload); sigs+=1
            except (InvalidSignature,ValueError): ok=False
        if not ok: broken+=1
        prev=e["entry_hash"]
    ck("chain intact",broken==0); ck("signatures",sigs==4)
    ck("root recomputed",root([e["entry_hash"] for e in exp["entries"]])==exp["root"])
    rec=exp["receipt"]
    ck("receipt verifies",V.verify_receipt(rec,pin=V.Q.h(mem),digest=exp["root"])["verdict"]=="NOTARIZED")
    okp=0
    for i,e in enumerate(exp["entries"]):
        if i<len(exp["proofs"]) and verify(e["entry_hash"],exp["proofs"][i],exp["root"]): okp+=1
    ck("all proofs verify",okp==4)
    bad=[n for n,ok in checks if not ok]
    for n,ok in checks: print(("PASS " if ok else "FAIL ")+n)
    print(f"{len(checks)-len(bad)}/{len(checks)} checks passed"); return 0 if not bad else 1
if __name__=="__main__": sys.exit(main())
