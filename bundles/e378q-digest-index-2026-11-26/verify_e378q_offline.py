#!/usr/bin/env python3
import hashlib,json,sys
from pathlib import Path
S="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
EX={"E378Q_MANIFEST.json","E378Q_SIGNED_BODY.json","E378Q_VERIFICATION_RESULTS.json","E378Q_TAMPER_RESULTS.json","MANIFEST.json","MERKLE_ROOT.txt","PUBLICATION.json","E378Q_OMEGA_SEAL.json"}
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(paths):
    l=sorted(sha(p.read_bytes()) for p in paths)
    if not l: return sha(b"")
    while len(l)>1:
        if len(l)%2: l.append(l[-1])
        l=[sha((l[i]+l[i+1]).encode()) for i in range(0,len(l),2)]
    return l[0]
def main():
    d=Path(sys.argv[1] if len(sys.argv)>1 else ".").resolve()
    rep=json.loads((d/"E378Q_RUN_REPORT.json").read_text()); pre=json.loads((d/"E378Q_PREREGISTRATION.json").read_text())
    frz=json.loads((d/"E378Q_PREREGISTRATION_FREEZE.json").read_text()); ext=json.loads((d/"E378Q_EXTERNAL_REVIEW_STATUS.json").read_text())
    man=json.loads((d/"E378Q_MANIFEST.json").read_text()); m=rep["measurements"]; checks=[]
    def ck(n,ok): checks.append((n,bool(ok)))
    ck("schema",rep["schema"]=="cain42.e378q.run_report.v1"); ck("evolution",rep["evolution"]=="E378-Q"); ck("status line",rep["status"]==S)
    ck("prereg hash",sha((d/"E378Q_PREREGISTRATION.json").read_bytes())==frz["preregistration_sha256"])
    rp=m["replay"]; di=m["distinct"]; te=m["tenant"]; co=m["control"]
    ck("replay same sequence",rp["status"]==[200,200] and rp["sequences"][0]==rp["sequences"][1])
    ck("replay marked",rp["hit"][1]=="hit" and rp["replay"][1] is True)
    ck("receipts identical",rp["receipts_equal"] is True)
    ck("distinct new sequence",di["status"]==200 and di["sequence"] not in rp["sequences"])
    ck("tenant new sequence",te["status"]==200 and te["sequence"] not in (rp["sequences"][0],di["sequence"]))
    ck("control two sequences",co["status"]==[200,200] and co["sequences"][0]!=co["sequences"][1])
    ck("index hit",rep["index"]["hits"]>=1 and rep["index"]["entries"]==3)
    ck("receipts verify",all(v=="NOTARIZED" for v in rep["hypotheses"]["H6_receipts_verify_offline"]["verdicts"].values()))
    H=rep["hypotheses"]
    rec={"H1_replay_same_sequence":rp["sequences"][0]==rp["sequences"][1],
         "H2_replay_marked":rp["hit"][1]=="hit" and rp["replay"][1] is True,
         "H3_tenant_scope":te["sequence"] not in (rp["sequences"][0],di["sequence"]),
         "H4_distinct_digest_new_sequence":di["sequence"] not in rp["sequences"],
         "H5_control_without_index":co["sequences"][0]!=co["sequences"][1],
         "H6_receipts_verify_offline":all(v=="NOTARIZED" for v in H["H6_receipts_verify_offline"]["verdicts"].values())}
    for k,v in rec.items(): ck("hypothesis "+k,H[k]["verdict"]==("SUPPORTED" if v else "NOT_SUPPORTED"))
    ck("verdict",rep["verdict"]=="QUORUM_DIGEST_INDEX_SUPPORTED" and all(H[k]["verdict"]=="SUPPORTED" for k in H if not k.startswith("H7")))
    ck("external blocked",H["H7_external_review"]["verdict"]=="BLOCKED" and ext["status"]=="NOT_OBTAINED")
    ck("model calls zero",rep["resources"]["model_calls"]==0 and rep["resources"]["api_spend_usd"]==0.0)
    ck("quorum engines",rep["resources"]["engines"]==4 and rep["resources"]["quorum"]==3)
    ck("limits",len(rep["limits"])==6); ck("wrapper documented","notarize_indexed" in pre["design"]["wrapper"]); ck("in-process stated","In-process" in pre["limits"][0])
    ck("headline matches",man["headline"]["verdict"]==rep["verdict"])
    files=sorted(p for p in d.rglob("*") if p.is_file() and str(p.relative_to(d)) not in EX and "__pycache__" not in p.parts and not p.name.endswith(("-wal","-shm")))
    ck("manifest files",man["files"]=={str(p.relative_to(d)):sha(p.read_bytes()) for p in files}); ck("merkle root",man["merkle_root"]==merkle(files))
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        pk=serialization.load_pem_public_key((d/"E378Q_PUBKEY.pem").read_bytes()) if (d/"E378Q_PUBKEY.pem").exists() else Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
        pk.verify(bytes.fromhex(man["signature"]),canon({k:v for k,v in man.items() if k!="signature"})); ck("manifest signature",True)
    except Exception as e: ck(f"manifest signature ({type(e).__name__})",False)
    ck("verifiers shipped",(d/"verify_qaas_receipt.py").exists() and (d/"verify_pbft_qc_bundle.py").exists())
    ck("status in summary",S in (d/"E378Q_PUBLIC_SUMMARY.md").read_text()); ck("no api key","CAIN_API_KEY=" not in (d/"E378Q_RUN_REPORT.json").read_text())
    bad=[n for n,ok in checks if not ok]
    for n,ok in checks: print(("PASS " if ok else "FAIL ")+n)
    print(f"{len(checks)-len(bad)}/{len(checks)} checks passed"); return 0 if not bad else 1
if __name__=="__main__": sys.exit(main())
