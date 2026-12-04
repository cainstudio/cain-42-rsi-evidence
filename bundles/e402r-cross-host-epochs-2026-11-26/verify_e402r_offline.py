#!/usr/bin/env python3
"""E402-R auditor: remote-only cross-host log with chained epoch headers and proofs."""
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
    return {"schema":"cain42.memory.entry.v9","seq":int(e["seq"]),"epoch":int(e["epoch"]),
            "tenant":e["tenant"],"agent":e["agent"],"key":e["key"],"value":e["value"],
            "prev":e["prev"],"created_at":float(e["created_at"])}

def main() -> int:
    d=Path(sys.argv[1] if len(sys.argv)>1 else ".").resolve()
    for cand in (d, Path(__file__).resolve().parent, Path(__file__).resolve().parents[3]/"scripts"/"cain42_bft"):
        if (Path(cand)/"verify_qaas_receipt.py").exists(): sys.path.insert(0,str(cand)); break
    import verify_qaas_receipt as V
    exp=json.loads((d/"EXPORT.json").read_text()); mem=json.loads((d/"MEMBERSHIP.json").read_text())
    checks=[]
    def ck(n,ok): checks.append((n,bool(ok)))
    ck("schema",exp.get("schema")=="cain42.e402r.export.v1")
    ck("remote source",exp.get("source_host")=="root@45.76.169.191")
    ens=exp["entries"]; hs=exp["headers"]
    ck("8 entries",len(ens)==8); ck("2 epochs",len(hs)==2 and [h["epoch"] for h in hs]==[1,2])
    prev=""; broken=0; sigs=0
    for e in ens:
        pub=exp["agents"].get(e["agent"]); payload=canon(base(e))
        ok=e["prev"]==prev and bool(pub) and sha(payload+bytes.fromhex(e["sig"]))==e["entry_hash"]
        if ok:
            try:
                Ed25519PublicKey.from_public_bytes(bytes.fromhex(pub)).verify(bytes.fromhex(e["sig"]),payload); sigs+=1
            except (InvalidSignature,ValueError): ok=False
        if not ok: broken+=1
        prev=e["entry_hash"]
    ck("entry chains",broken==0); ck("entry signatures",sigs==8)
    prev_root=""; chain=True; hdr=0; recv=0
    for h in hs:
        body={k:v for k,v in h.items() if k not in ("sig","receipt","receipt_verify")}
        chunk=[e["entry_hash"] for e in ens if e["epoch"]==h["epoch"]]
        good=root(chunk)==h["root"] and h["prev_root"]==prev_root and h["count"]==len(chunk)
        try:
            Ed25519PublicKey.from_public_bytes(bytes.fromhex(h["signer_pubkey"])).verify(bytes.fromhex(h["sig"]),canon(body)); hdr+=1
        except (InvalidSignature,ValueError): good=False
        if V.verify_receipt(h["receipt"],pin=V.Q.h(mem),digest=sha(canon(body)))["verdict"]=="NOTARIZED": recv+=1
        else: good=False
        chain &= good; prev_root=h["root"]
    ck("root chain",chain); ck("header signatures",hdr==2); ck("header receipts",recv==2)
    okp=0
    for e in ens:
        ps=exp["proofs"][str(e["epoch"])]; i=[x["entry_hash"] for x in ens if x["epoch"]==e["epoch"]].index(e["entry_hash"])
        if i<len(ps) and verify(e["entry_hash"],ps[i],hs[e["epoch"]-1]["root"]): okp+=1
    ck("epoch proofs",okp==8)
    ck("old epoch valid",verify(ens[0]["entry_hash"],exp["proofs"]["1"][0],hs[0]["root"]))
    ck("wrong epoch rejected",not verify(ens[0]["entry_hash"],exp["proofs"]["1"][0],hs[1]["root"]))
    bad=[n for n,ok in checks if not ok]
    for n,ok in checks: print(("PASS " if ok else "FAIL ")+n)
    print(f"{len(checks)-len(bad)}/{len(checks)} checks passed"); return 0 if not bad else 1
if __name__=="__main__": sys.exit(main())
