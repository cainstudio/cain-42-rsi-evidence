#!/usr/bin/env python3
"""E386-F standalone verifier (stdlib + cryptography; imports no CAIN code)."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
S="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
EX={"E386F_MANIFEST.json","E386F_SIGNED_BODY.json","E386F_VERIFICATION_RESULTS.json","MANIFEST.json","MERKLE_ROOT.txt","PUBLICATION.json","E386F_OMEGA_SEAL.json","E386F_TAMPER_RESULTS.json"}
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
def merkle(paths):
    leaves=sorted(sha(p.read_bytes()) for p in paths)
    if not leaves: return sha(b"")
    while len(leaves)>1:
        if len(leaves)%2: leaves.append(leaves[-1])
        leaves=[sha((leaves[i]+leaves[i+1]).encode()) for i in range(0,len(leaves),2)]
    return leaves[0]
def verify_record(rec,pubs):
    body={k:rec[k] for k in ("domain","seq","kind","fact","value","writer","nonce","ts")}
    try: Ed25519PublicKey.from_public_bytes(bytes.fromhex(pubs[rec["writer"]])).verify(bytes.fromhex(rec["sig"]),canon(body))
    except Exception: return False
    return sha((rec["prev"]+sha(canon(body)+rec["sig"].encode())).encode())==rec["hash"]
def chain_ok(records,domain,pubs):
    prev="0"*64
    for rec in sorted([r for r in records if r["domain"]==domain],key=lambda r:r["seq"]):
        if rec["prev"]!=prev or not verify_record(rec,pubs): return False
        prev=rec["hash"]
    return True
def main():
    d=Path(sys.argv[1] if len(sys.argv)>1 else "."); checks=[]
    def ck(n,c): checks.append((n,bool(c)))
    man=json.loads((d/"E386F_MANIFEST.json").read_text()); pre=json.loads((d/"E386F_PREREGISTRATION.json").read_text()); frz=json.loads((d/"E386F_PREREGISTRATION_FREEZE.json").read_text()); rep=json.loads((d/"E386F_RUN_REPORT.json").read_text()); salt=json.loads((d/"E386F_SALT_REVEALED.json").read_text()); acc=json.loads((d/"E386F_ACCEPTANCE_REGISTRY.json").read_text()); dev=json.loads((d/"E386F_DEVIATIONS.json").read_text()); led=rep["ledger"]
    ck("schema",man.get("schema")=="cain42.e386f.manifest.v1" and rep.get("evolution")=="E386-F")
    files=sorted(p for p in d.rglob("*") if p.is_file() and str(p.relative_to(d)) not in EX and "__pycache__" not in p.parts)
    ck("files",set(man["files"])=={str(p.relative_to(d)) for p in files}); ck("hashes",all(sha(p.read_bytes())==man["files"][str(p.relative_to(d))] for p in files)); ck("merkle",man["merkle_root"]==merkle(files)); ck("merkle file",(d/"MERKLE_ROOT.txt").read_text().strip()==man["merkle_root"])
    body=json.loads((d/"E386F_SIGNED_BODY.json").read_text()); pub=Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])); pub.verify(bytes.fromhex(man["signature"]),canon(body)); ck("signature",True)
    ck("freeze",sha((d/"E386F_PREREGISTRATION.json").read_bytes())==frz["preregistration_sha256"]==rep["preregistration_sha256"]); ck("salts",all(sha(bytes.fromhex(v))==pre["salt_commitment_sha256"][k] for k,v in salt["salts"].items())); ck("source withheld",not any(q.name in ("run.py","verify.py") for q in d.rglob("*") if q.is_file()))
    records,pubs=led["records"],led["pubs"]; ck("record count",len(records)==20); ck("record signatures",all(verify_record(r,pubs) for r in records)); ck("chain A",chain_ok(records,"A",pubs)); ck("chain B",chain_ok(records,"B",pubs))
    by={}
    for r in records: by.setdefault(r["fact"],[]).append(r)
    conflicts=sorted(f for f,rs in by.items() if len({r["value"] for r in rs})>1)
    ck("claims",len(by)==10 and all(len(v)==2 for v in by.values())); ck("conflicts",conflicts==[0,1,2])
    ck("reported checks",all(rep["checks"].values())); ck("reported conflicts",all(v["conflicts"]==[0,1,2] for v in rep["runs"].values())); ck("reported random",all(v["random_facts"]!=[0,1,2] for v in rep["runs"].values())); ck("conflict audit",rep["runs"]["primary"]["audit_conflict"]=={"0":"truth-0","1":"truth-1","2":"truth-2"})
    ck("random miss",rep["runs"]["primary"]["random_facts"]!=[0,1,2])
    expected={"H1_no_silent_overwrite":"SUPPORTED","H2_conflicts_detected":"SUPPORTED","H3_conflict_first_audit":"SUPPORTED","H4_blind_merge_hides":"SUPPORTED","H5_random_budget_is_not_enough":"SUPPORTED","H6_no_authority":"SUPPORTED","H7_replication":"SUPPORTED","H8_external_review":"BLOCKED"}
    ck("hypotheses",{k:v["verdict"] for k,v in rep["hypotheses"].items()}==expected); ck("verdict",rep["verdict"]=="CROSS_DOMAIN_CONFLICT_AUDITED"); ck("report verdict",f"**Preregistered verdict: {rep['verdict']}.**" in (d/"E386F_FINAL_REPORT.md").read_text()); ck("public summary",rep["verdict"] in (d/"E386F_PUBLIC_SUMMARY.md").read_text()); ck("acceptance",acc["verdict"]==rep["verdict"]); ck("deviations",len(dev["deviations"])==0); ck("resources",rep["resources"]["model_calls"]==0); ck("status",rep["status"]==S and man["status"]==S)
    bad=[n for n,ok in checks if not ok]
    for n,ok in checks: print(("PASS " if ok else "FAIL ")+n)
    print(f"{len(checks)-len(bad)}/{len(checks)} checks passed"); return 0 if not bad else 1
if __name__=="__main__": sys.exit(main())
