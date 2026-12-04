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
    b=Path(d); rep=json.loads((b/"E376N_RUN_REPORT.json").read_text()); pre=json.loads((b/"E376N_PREREGISTRATION.json").read_text()); man=json.loads((b/"E376N_MANIFEST.json").read_text()); frz=json.loads((b/"E376N_PREREGISTRATION_FREEZE.json").read_text()); salts=json.loads((b/"E376N_SALT_REVEALED.json").read_text())
    ck(rep["schema"]=="cain42.e376n.run.v1","schema"); ck(rep["evolution"]=="E376-N","evolution"); ck(rep["model_calls"]==0,"calls"); ck(sha((b/"E376N_PREREGISTRATION.json").read_bytes())==frz["preregistration_sha256"],"prereg"); ck(pre["salt_commitment_sha256"]==rep["salt_commitment_sha256"],"salts")
    for s in ("primary","replication"): ck(sha(bytes.fromhex(salts[s]))==pre["salt_commitment_sha256"][s],f"salt {s}")
    eps=rep["episodes"]; ck(len(eps)==48,"48 episodes"); ck(sum(1 for e in eps if e["salt"]=="primary")==24,"24 primary")
    for e in eps:
        tag=e["id"]; r0=int(e["r0_mask"],16); f1=r0^(1<<e["r1"]); f2=r0 if e["drift"]=="INSIDE" else f1^(1<<e["r2"])
        ck(f1==int(e["f1_mask"],16) and f2==int(e["f2_mask"],16),f"{tag} masks"); ck(e["E"]==[e["r1"]],f"{tag} E"); ck(len(e["policies"])==25,f"{tag} 25 cells")
        ck(e["policies"]["DUAL_SOURCE@0.001"]["final_correct"] is True and e["policies"]["DUAL_SOURCE@0.05"]["final_correct"] is True,f"{tag} dual")
    prev="0"*64; ok=True
    for i,row in enumerate(rep["chain"]):
        hh=sha((prev+sha(canon(eps[i]))).encode())
        if row["hash"]!=hh or row["prev"]!=prev or row["i"]!=i: ok=False
        prev=hh
    ck(ok,"chain"); ck(len(rep["chain"])==48,"chain length")
    H=rep["hypotheses"]
    for k in ("H1_low_noise_exact","H3_sel_ge_r3","H4_dual_clean"): ck(H[k]["verdict"]=="SUPPORTED",k)
    for k in ("H2_r3_curve","H5_tolerance_blind","H6_replication"): ck(H[k]["verdict"]=="NOT_SUPPORTED",k)
    ck(H["H7_external_review"]["verdict"]=="BLOCKED","H7"); ck(rep["verdict"]=="NOT_SUPPORTED_NOISE_CURVE","verdict"); ck(rep["replication_verdict"]=="NOT_SUPPORTED","replication")
    p=rep["summaries"]["primary"]["curve"]; a=rep["summaries"]["all"]["cells"]
    ck(p["R3"]["0.01"]==24 and p["R3"]["0.05"]==14,"R3 curve"); ck(p["SEL"]["0.05"]==17,"SEL 5"); ck(p["DUAL_SOURCE"]["0.05"]==24,"DUAL 5"); ck(p["SINGLE"]["0.001"]==24,"single low")
    ck(a["DUAL_SOURCE@0.05"]["final_correct"]==48,"dual all"); ck(a["TOL1@0.001"]["wrong_mean"]==50 and a["TOL1@0.01"]["final_correct"]>0,"TOL1 noise")
    try:
        from cryptography.hazmat.primitives import serialization
        body={k:v for k,v in man.items() if k!="signature"}; pub=serialization.load_pem_public_key((b/"E376N_PUBKEY.pem").read_bytes()); pub.verify(bytes.fromhex(man["signature"]),canon(body)); ck(True,"signature")
    except Exception as ex: ck(False,"signature",str(ex))
    files=sorted(p for p in b.rglob("*") if p.is_file() and p.name not in {"E376N_MANIFEST.json","E376N_SIGNED_BODY.json","E376N_VERIFICATION_RESULTS.json","E376N_TAMPER_RESULTS.json","MANIFEST.json","MERKLE_ROOT.txt","PUBLICATION.json","E376N_OMEGA_SEAL.json"} and "__pycache__" not in p.parts)
    leaves=sorted(sha(p.read_bytes()) for p in files)
    while len(leaves)>1:
        if len(leaves)%2: leaves.append(leaves[-1])
        leaves=[sha((leaves[i]+leaves[i+1]).encode()) for i in range(0,len(leaves),2)]
    ck(leaves[0]==man["merkle_root"],"merkle"); ck(not any(p.suffix==".py" and "verify" not in p.name and "tamper" not in p.name for p in files),"no source"); ck(any(p.name=="verify_e376n_offline.py" for p in files),"verifier")
    print(f"E376-N offline verification: {CHECKS[0]-len(FAILS)}/{CHECKS[0]} checks passed")
    for f in FAILS[:20]: print("FAIL:",f)
    return 0 if not FAILS else 1
if __name__=="__main__": sys.exit(main(sys.argv[1] if len(sys.argv)>1 else "."))
