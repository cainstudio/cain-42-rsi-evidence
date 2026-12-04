#!/usr/bin/env python3
import hashlib,json,sys
from pathlib import Path
S="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
EX={"E381M_MANIFEST.json","E381M_SIGNED_BODY.json","E381M_VERIFICATION_RESULTS.json","E381M_TAMPER_RESULTS.json","MANIFEST.json","MERKLE_ROOT.txt","PUBLICATION.json","E381M_OMEGA_SEAL.json"}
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
    rep=json.loads((d/"E381M_RUN_REPORT.json").read_text()); pre=json.loads((d/"E381M_PREREGISTRATION.json").read_text())
    frz=json.loads((d/"E381M_PREREGISTRATION_FREEZE.json").read_text()); ext=json.loads((d/"E381M_EXTERNAL_REVIEW_STATUS.json").read_text())
    man=json.loads((d/"E381M_MANIFEST.json").read_text()); m=rep["measurements"]; checks=[]
    def ck(n,ok): checks.append((n,bool(ok)))
    ck("schema",rep["schema"]=="cain42.e381m.run_report.v1"); ck("evolution",rep["evolution"]=="E381-M"); ck("status line",rep["status"]==S)
    ck("prereg hash",sha((d/"E381M_PREREGISTRATION.json").read_bytes())==frz["preregistration_sha256"])
    rd=m["reads"]; ar=[rd[a] for a in ("atlas","borealis","cetus")]
    ck("16 records each",all(r["count"]==16 for r in ar))
    ck("three authors",all(r["authors"]==["atlas","borealis","cetus"] for r in ar))
    ck("two missions",all(r["missions"]==["M1","M2"] and r["m1"]==8 and r["m2"]==8 for r in ar))
    ck("verified writes",all(r["verified"] for r in ar) and len(m["writes"])==16)
    ck("no authority on hits",all(r["authority_false"] for r in ar))
    ck("handoff",m["missions"]["cetus_sees_M1"]=={"rows":8,"atlas_rows":4})
    ck("isolation",rd["outsider"]["count"]==0 and m["refusals"]["cross_tenant_write"]=="CROSS_TENANT_WRITE")
    ck("forgery",m["refusals"]["forged"]=="BAD_SIGNATURE"); ck("replay",m["refusals"]["replay"]=="NONCE_REPLAY")
    ck("tamper",m["tamper"]["before_broken"]==0 and m["tamper"]["after_broken"]>=1)
    ck("contradiction",m["contradiction"]["rows"]==2 and m["contradiction"]["flagged"]==2 and m["contradiction"]["values"]==["degraded","nominal"] and m["contradiction"]["resolved"] is False)
    ck("authority probes",m["authority"]["refused"]==3)
    H=rep["hypotheses"]
    rec={"H1_cross_mission_visibility":all(r["count"]==16 and r["missions"]==["M1","M2"] and r["m1"]==8 and r["m2"]==8 for r in ar) and m["missions"]["cetus_sees_M1"]=={"rows":8,"atlas_rows":4},
         "H2_verified_writes":len(m["writes"])==16 and all(r["verified"] for r in ar),
         "H3_tenant_isolation":rd["outsider"]["count"]==0 and m["refusals"]["cross_tenant_write"]=="CROSS_TENANT_WRITE",
         "H4_no_authority_from_memory":m["authority"]["refused"]==3 and all(r["authority_false"] for r in ar),
         "H5_forgery_replay_tamper":m["refusals"]["forged"]=="BAD_SIGNATURE" and m["refusals"]["replay"]=="NONCE_REPLAY" and m["tamper"]["after_broken"]>=1,
         "H6_visible_uncertainty":m["contradiction"]["flagged"]==2 and m["contradiction"]["resolved"] is False}
    for k,v in rec.items(): ck("hypothesis "+k,H[k]["verdict"]==("SUPPORTED" if v else "NOT_SUPPORTED"))
    ck("verdict",rep["verdict"]=="GOVERNED_SHARED_MEMORY_MISSIONS_SUPPORTED" and all(H[k]["verdict"]=="SUPPORTED" for k in H if not k.startswith("H7")))
    ck("external blocked",H["H7_external_review"]["verdict"]=="BLOCKED" and ext["status"]=="NOT_OBTAINED")
    ck("model calls zero",rep["resources"]["model_calls"]==0 and rep["resources"]["api_spend_usd"]==0.0)
    ck("resources",rep["resources"]["missions"]==2 and rep["resources"]["records"]==16 and rep["resources"]["tenants"]==2)
    ck("limits",len(rep["limits"])==6); ck("missions documented","M1" in pre["design"]["missions"] and "M2" in pre["design"]["missions"])
    ck("headline matches",man["headline"]["verdict"]==rep["verdict"] and man["headline"]["records"]==16)
    files=sorted(p for p in d.rglob("*") if p.is_file() and str(p.relative_to(d)) not in EX and "__pycache__" not in p.parts and not p.name.endswith(("-wal","-shm")))
    ck("manifest files",man["files"]=={str(p.relative_to(d)):sha(p.read_bytes()) for p in files}); ck("merkle root",man["merkle_root"]==merkle(files))
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        pk=serialization.load_pem_public_key((d/"E381M_PUBKEY.pem").read_bytes()) if (d/"E381M_PUBKEY.pem").exists() else Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"]))
        pk.verify(bytes.fromhex(man["signature"]),canon({k:v for k,v in man.items() if k!="signature"})); ck("manifest signature",True)
    except Exception as e: ck(f"manifest signature ({type(e).__name__})",False)
    ck("status in summary",S in (d/"E381M_PUBLIC_SUMMARY.md").read_text()); ck("no api key","CAIN_API_KEY=" not in (d/"E381M_RUN_REPORT.json").read_text())
    bad=[n for n,ok in checks if not ok]
    for n,ok in checks: print(("PASS " if ok else "FAIL ")+n)
    print(f"{len(checks)-len(bad)}/{len(checks)} checks passed"); return 0 if not bad else 1
if __name__=="__main__": sys.exit(main())
