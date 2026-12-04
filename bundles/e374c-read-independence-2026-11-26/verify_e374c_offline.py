#!/usr/bin/env python3
import hashlib,json,sys
from pathlib import Path
FAILS=[]; CHECKS=[0]
def ck(c,n,d=""):
    CHECKS[0]+=1
    if not c: FAILS.append(f"{n}: {d}")
def sha(b): return hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def main(d):
    b=Path(d); rep=json.loads((b/"E374C_RUN_REPORT.json").read_text()); pre=json.loads((b/"E374C_PREREGISTRATION.json").read_text()); man=json.loads((b/"E374C_MANIFEST.json").read_text()); frz=json.loads((b/"E374C_PREREGISTRATION_FREEZE.json").read_text()); salts=json.loads((b/"E374C_SALT_REVEALED.json").read_text())
    ck(rep["schema"]=="cain42.e374c.run.v1","schema"); ck(rep["evolution"]=="E374-C","evolution"); ck(rep["model_calls"]==0,"calls"); ck(sha((b/"E374C_PREREGISTRATION.json").read_bytes())==frz["preregistration_sha256"],"prereg"); ck(pre["salt_commitment_sha256"]==rep["salt_commitment_sha256"],"salts")
    for s in ("primary","replication"): ck(sha(bytes.fromhex(salts[s]))==pre["salt_commitment_sha256"][s],f"salt {s}")
    eps=rep["episodes"]; ck(len(eps)==48,"48 episodes"); ck(sum(1 for e in eps if e["salt"]=="primary")==24,"24 primary")
    for e in eps:
        tag=e["id"]; r0=int(e["r0_mask"],16); f1=r0^(1<<e["r1"]); f2=r0 if e["drift"]=="INSIDE" else f1^(1<<e["r2"])
        ck(f1==int(e["f1_mask"],16) and f2==int(e["f2_mask"],16),f"{tag} masks"); ck(e["E"]==[e["r1"]],f"{tag} E"); ck(len(e["policies"])==5,f"{tag} 5 policies")
        ck(e["policies"]["DUAL_SOURCE"]["final_correct"] is True and e["policies"]["DUAL_SOURCE"]["false_revocations"]==0,f"{tag} dual source")
        ck(e["policies"]["SHARED_R3"]["final_correct"] is False or e["policies"]["SHARED_R3"]["false_revocations"]>0,f"{tag} shared")
    prev="0"*64; ok=True
    for i,row in enumerate(rep["chain"]):
        hh=sha((prev+sha(canon(eps[i]))).encode())
        if row["hash"]!=hh or row["prev"]!=prev or row["i"]!=i: ok=False
        prev=hh
    ck(ok,"chain"); ck(len(rep["chain"])==48,"chain length")
    H=rep["hypotheses"]
    for k in ("H2_shared_read_fault_breaks_majority","H3_second_source_repairs_source_fault","H5_second_source_cost"): ck(H[k]["verdict"]=="SUPPORTED",f"{k}")
    for k in ("H1_independent_reads_work","H4_world_fault_defeats_both_sources","H6_replication"): ck(H[k]["verdict"]=="NOT_SUPPORTED",f"{k}")
    ck(H["H7_external_review"]["verdict"]=="BLOCKED","H7"); ck(rep["verdict"]=="NOT_SUPPORTED_READ_INDEPENDENCE","verdict"); ck(rep["replication_verdict"]=="NOT_SUPPORTED","replication")
    c=rep["summaries"]["all"]["cells"]
    ck(c["DUAL_SOURCE"]["final_correct"]==48,"dual all"); ck(c["SHARED_R3"]["final_correct"]<=12,"shared all"); ck(c["DUAL_WORLD"]["final_correct"]<=12,"world all"); ck(c["DUAL_SOURCE"]["false_rev_mean"]==0,"dual false")
    try:
        from cryptography.hazmat.primitives import serialization
        body={k:v for k,v in man.items() if k!="signature"}; pub=serialization.load_pem_public_key((b/"E374C_PUBKEY.pem").read_bytes()); pub.verify(bytes.fromhex(man["signature"]),canon(body)); ck(True,"signature")
    except Exception as ex: ck(False,"signature",str(ex))
    files=sorted(p for p in b.rglob("*") if p.is_file() and p.name not in {"E374C_MANIFEST.json","E374C_SIGNED_BODY.json","E374C_VERIFICATION_RESULTS.json","E374C_TAMPER_RESULTS.json","MANIFEST.json","MERKLE_ROOT.txt","PUBLICATION.json","E374C_OMEGA_SEAL.json"} and "__pycache__" not in p.parts)
    leaves=sorted(sha(p.read_bytes()) for p in files)
    while len(leaves)>1:
        if len(leaves)%2: leaves.append(leaves[-1])
        leaves=[sha((leaves[i]+leaves[i+1]).encode()) for i in range(0,len(leaves),2)]
    ck(leaves[0]==man["merkle_root"],"merkle"); ck(not any(p.suffix==".py" and "verify" not in p.name and "tamper" not in p.name for p in files),"no source"); ck(any(p.name=="verify_e374c_offline.py" for p in files),"verifier")
    print(f"E374-C offline verification: {CHECKS[0]-len(FAILS)}/{CHECKS[0]} checks passed")
    for f in FAILS[:20]: print("FAIL:",f)
    return 0 if not FAILS else 1
if __name__=="__main__": sys.exit(main(sys.argv[1] if len(sys.argv)>1 else "."))
