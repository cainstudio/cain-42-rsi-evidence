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
    b=Path(d); rep=json.loads((b/"E378S_RUN_REPORT.json").read_text()); pre=json.loads((b/"E378S_PREREGISTRATION.json").read_text()); man=json.loads((b/"E378S_MANIFEST.json").read_text()); frz=json.loads((b/"E378S_PREREGISTRATION_FREEZE.json").read_text()); salts=json.loads((b/"E378S_SALT_REVEALED.json").read_text())
    ck(rep["schema"]=="cain42.e378s.run.v1","schema"); ck(rep["evolution"]=="E378-S","evolution"); ck(rep["model_calls"]==0,"calls"); ck(sha((b/"E378S_PREREGISTRATION.json").read_bytes())==frz["preregistration_sha256"],"prereg"); ck(pre["salt_commitment_sha256"]==rep["salt_commitment_sha256"],"salts")
    for s in ("primary","replication"): ck(sha(bytes.fromhex(salts[s]))==pre["salt_commitment_sha256"][s],f"salt {s}")
    eps=rep["episodes"]; ck(len(eps)==48,"48 episodes")
    for e in eps:
        tag=e["id"]; r0=int(e["r0_mask"],16); f1=r0^(1<<e["r1"]); f2=r0 if e["drift"]=="INSIDE" else f1^(1<<e["r2"])
        ck(f1==int(e["f1_mask"],16) and f2==int(e["f2_mask"],16),f"{tag} masks"); ck(e["E"]==[e["r1"]],f"{tag} E"); ck(len(e["policies"])==15,f"{tag} cells")
        ck("DUAL_ESCALATE_CLEAN@0.05" in e["policies"],f"{tag} escalate cell")
    prev="0"*64; ok=True
    for i,row in enumerate(rep["chain"]):
        hh=sha((prev+sha(canon(eps[i]))).encode())
        if row["hash"]!=hh or row["prev"]!=prev or row["i"]!=i: ok=False
        prev=hh
    ck(ok,"chain"); ck(len(rep["chain"])==48,"chain")
    H=rep["hypotheses"]
    for k in ("H1_clean_second_source","H2_fallible_second_source","H4_escalation_cost","H5_fallible_escalation"): ck(H[k]["verdict"]=="SUPPORTED",k)
    for k in ("H3_tie_escalation_clean","H6_replication"): ck(H[k]["verdict"]=="NOT_SUPPORTED",k)
    ck(H["H7_external_review"]["verdict"]=="BLOCKED","H7"); ck(rep["verdict"]=="NOT_SUPPORTED_TIE_ESCALATION","verdict"); ck(rep["replication_verdict"]=="NOT_SUPPORTED","repl")
    p=rep["summaries"]["primary"]; ck(p["exact"]["DUAL_NOCHANGE"]["0.05"]==23,"dual exact"); ck(p["exact"]["DUAL_ESCALATE_CLEAN"]["0.05"]==23,"escalate exact"); ck(p["cells"]["DUAL_ESCALATE_CLEAN@0.05"]["false_rev_mean"]>0,"residual false")
    try:
        from cryptography.hazmat.primitives import serialization
        body={k:v for k,v in man.items() if k!="signature"}; pub=serialization.load_pem_public_key((b/"E378S_PUBKEY.pem").read_bytes()); pub.verify(bytes.fromhex(man["signature"]),canon(body)); ck(True,"sig")
    except Exception as ex: ck(False,"sig",str(ex))
    files=sorted(p for p in b.rglob("*") if p.is_file() and p.name not in {"E378S_MANIFEST.json","E378S_SIGNED_BODY.json","E378S_VERIFICATION_RESULTS.json","E378S_TAMPER_RESULTS.json","MANIFEST.json","MERKLE_ROOT.txt","PUBLICATION.json","E378S_OMEGA_SEAL.json"} and "__pycache__" not in p.parts)
    leaves=sorted(sha(p.read_bytes()) for p in files)
    while len(leaves)>1:
        if len(leaves)%2: leaves.append(leaves[-1])
        leaves=[sha((leaves[i]+leaves[i+1]).encode()) for i in range(0,len(leaves),2)]
    ck(leaves[0]==man["merkle_root"],"merkle"); ck(not any(p.suffix==".py" and "verify" not in p.name and "tamper" not in p.name for p in files),"source"); ck(any(p.name=="verify_e378s_offline.py" for p in files),"verifier")
    print(f"E378-S offline verification: {CHECKS[0]-len(FAILS)}/{CHECKS[0]} checks passed")
    for f in FAILS[:10]: print("FAIL:",f)
    return 0 if not FAILS else 1
if __name__=="__main__": sys.exit(main(sys.argv[1] if len(sys.argv)>1 else "."))
