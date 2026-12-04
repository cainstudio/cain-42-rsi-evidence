#!/usr/bin/env python3
"""E387-F standalone verifier (stdlib + cryptography; imports no CAIN code)."""
from __future__ import annotations
import hashlib, json, sys
from collections import Counter
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
S="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
EX={"E387F_MANIFEST.json","E387F_SIGNED_BODY.json","E387F_VERIFICATION_RESULTS.json","MANIFEST.json","MERKLE_ROOT.txt","PUBLICATION.json","E387F_OMEGA_SEAL.json","E387F_TAMPER_RESULTS.json"}
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
def merkle(paths):
    leaves=sorted(sha(p.read_bytes()) for p in paths)
    if not leaves: return sha(b"")
    while len(leaves)>1:
        if len(leaves)%2: leaves.append(leaves[-1])
        leaves=[sha((leaves[i]+leaves[i+1]).encode()) for i in range(0,len(leaves),2)]
    return leaves[0]
def verify_record(r,pubs):
    body={k:r[k] for k in ("domain","seq","kind","fact","value","writer","nonce","ts")}
    try: Ed25519PublicKey.from_public_bytes(bytes.fromhex(pubs[r["writer"]])).verify(bytes.fromhex(r["sig"]),canon(body))
    except Exception: return False
    return sha((r["prev"]+sha(canon(body)+r["sig"].encode())).encode())==r["hash"]
def chain_ok(records,d,pubs):
    prev="0"*64
    for r in sorted([x for x in records if x["domain"]==d],key=lambda x:x["seq"]):
        if r["prev"]!=prev or not verify_record(r,pubs): return False
        prev=r["hash"]
    return True
def majority(vals):
    v,n=Counter(vals).most_common(1)[0]; return v if n>=2 else None
def main():
    d=Path(sys.argv[1] if len(sys.argv)>1 else "."); checks=[]
    def ck(n,c): checks.append((n,bool(c)))
    man=json.loads((d/"E387F_MANIFEST.json").read_text()); pre=json.loads((d/"E387F_PREREGISTRATION.json").read_text()); frz=json.loads((d/"E387F_PREREGISTRATION_FREEZE.json").read_text()); rep=json.loads((d/"E387F_RUN_REPORT.json").read_text()); salt=json.loads((d/"E387F_SALT_REVEALED.json").read_text()); acc=json.loads((d/"E387F_ACCEPTANCE_REGISTRY.json").read_text()); dev=json.loads((d/"E387F_DEVIATIONS.json").read_text()); led=rep["ledger"]
    ck("schema",man.get("schema")=="cain42.e387f.manifest.v1" and rep.get("evolution")=="E387-F")
    files=sorted(p for p in d.rglob("*") if p.is_file() and str(p.relative_to(d)) not in EX and "__pycache__" not in p.parts)
    ck("files",set(man["files"])=={str(p.relative_to(d)) for p in files}); ck("hashes",all(sha(p.read_bytes())==man["files"][str(p.relative_to(d))] for p in files)); ck("merkle",man["merkle_root"]==merkle(files)); ck("merkle file",(d/"MERKLE_ROOT.txt").read_text().strip()==man["merkle_root"])
    body=json.loads((d/"E387F_SIGNED_BODY.json").read_text()); pub=Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])); pub.verify(bytes.fromhex(man["signature"]),canon(body)); ck("signature",True)
    ck("freeze",sha((d/"E387F_PREREGISTRATION.json").read_bytes())==frz["preregistration_sha256"]==rep["preregistration_sha256"]); ck("salts",all(sha(bytes.fromhex(v))==pre["salt_commitment_sha256"][k] for k,v in salt["salts"].items())); ck("source withheld",not any(q.name in ("run.py","verify.py") for q in d.rglob("*") if q.is_file()))
    records,pubs=led["records"],led["pubs"]; ck("record count",len(records)==20); ck("record signatures",all(verify_record(r,pubs) for r in records)); ck("chain A",chain_ok(records,"A",pubs)); ck("chain B",chain_ok(records,"B",pubs))
    by={}
    for r in records: by.setdefault(r["fact"],[]).append(r)
    conflicts=sorted(f for f,rs in by.items() if len({r["value"] for r in rs})>1)
    ck("conflicts",conflicts==[0,1,2])
    def truth(f): return f"truth-{f}"
    def bval(f): return next(r["value"] for r in by[f] if r["domain"]=="B")
    exp={}
    for p in ("TRUTH","B","MAJ3","B3"):
        vals={}
        for f in conflicts:
            vals[f]={"TRUTH":truth(f),"B":bval(f),"MAJ3":majority([truth(f),truth(f),bval(f)]),"B3":majority([bval(f),bval(f),bval(f)])}[p]
        exp[p]={"correct":sum(1 for f in conflicts if vals[f]==truth(f)),"wrong":sum(1 for f in conflicts if vals[f] not in (None,truth(f))),"resolved":len(vals),"selection":sorted(vals)}
    ck("reported checks",all(rep["checks"].values())); ck("reported conflicts",all(v["conflicts"]==[0,1,2] for v in rep["runs"].values())); ck("scores",rep["runs"]["primary"]["scores"]==exp)
    ck("truth",exp["TRUTH"]["correct"]==3 and exp["TRUTH"]["wrong"]==0); ck("biased",exp["B"]["correct"]==0 and exp["B"]["wrong"]==3); ck("maj3",exp["MAJ3"]["correct"]==3 and exp["MAJ3"]["wrong"]==0); ck("b3",exp["B3"]["correct"]==0 and exp["B3"]["wrong"]==3)
    expected={"H1_truthful_audit":"SUPPORTED","H2_biased_audit_inverts":"SUPPORTED","H3_two_of_three_absorbs":"SUPPORTED","H4_three_biased_inverts":"SUPPORTED","H5_conflict_selection":"SUPPORTED","H6_no_authority":"SUPPORTED","H7_replication":"SUPPORTED","H8_external_review":"BLOCKED"}
    ck("hypotheses",{k:v["verdict"] for k,v in rep["hypotheses"].items()}==expected); ck("verdict",rep["verdict"]=="FALLIBLE_CONFLICT_AUDIT_QUORUM_SUPPORTED"); ck("report verdict",f"**Preregistered verdict: {rep['verdict']}.**" in (d/"E387F_FINAL_REPORT.md").read_text()); ck("public summary",rep["verdict"] in (d/"E387F_PUBLIC_SUMMARY.md").read_text()); ck("acceptance",acc["verdict"]==rep["verdict"]); ck("deviations",len(dev["deviations"])==0); ck("resources",rep["resources"]["model_calls"]==0); ck("status",rep["status"]==S and man["status"]==S)
    bad=[n for n,ok in checks if not ok]
    for n,ok in checks: print(("PASS " if ok else "FAIL ")+n)
    print(f"{len(checks)-len(bad)}/{len(checks)} checks passed"); return 0 if not bad else 1
if __name__=="__main__": sys.exit(main())
