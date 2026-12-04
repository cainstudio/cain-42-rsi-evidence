#!/usr/bin/env python3
import hashlib,json,sys
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
FAILS=[]; CHECKS=[0]
def ck(c,n,d=""):
    CHECKS[0]+=1
    if not c: FAILS.append(f"{n}: {d}")
def sha(b): return hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def main(d):
    b=Path(d); rep=json.loads((b/"E392A_RUN_REPORT.json").read_text()); pre=json.loads((b/"E392A_PREREGISTRATION.json").read_text()); man=json.loads((b/"E392A_MANIFEST.json").read_text()); frz=json.loads((b/"E392A_PREREGISTRATION_FREEZE.json").read_text()); salts=json.loads((b/"E392A_SALT_REVEALED.json").read_text())
    ck(rep["schema"]=="cain42.e392a.run.v1","schema"); ck(rep["evolution"]=="E392-A","evolution"); ck(rep["model_calls"]==0,"calls"); ck(sha((b/"E392A_PREREGISTRATION.json").read_bytes())==frz["preregistration_sha256"],"prereg"); ck(pre["salt_commitment_sha256"]==rep["salt_commitment_sha256"],"salts")
    for s in ("primary","replication"): ck(sha(bytes.fromhex(salts[s]))==pre["salt_commitment_sha256"][s],f"salt {s}")
    ck(len(rep["stores"])==2,"2 stores")
    for st in rep["stores"]:
        rows=st["rows"]; ch=st["chain"]; ck(len(rows)==160 and len(ch)==160,f"{st['salt']} 160")
        prev="0"*64
        for r,c in zip(rows,ch):
            ck(c["prev"]==prev,"prev"); body={k:r[k] for k in ("agent","fact","value","nonce","pub")}
            try:
                Ed25519PublicKey.from_public_bytes(bytes.fromhex(r["pub"])).verify(bytes.fromhex(r["sig"]),canon(body)); ok=True
            except Exception: ok=False
            ck(ok,"sig"); exp=sha((prev+sha(canon({k:r[k] for k in ("agent","fact","value","nonce","pub","sig","liar")}))).encode()); ck(c["hash"]==exp,"hash"); prev=c["hash"]
    H=rep["hypotheses"]
    for k in ("H1_no_audit","H2_random_sample_misses","H3_disagreement_audit","H4_disagreement_beats_random","H5_full_audit","H6_replication"): ck(H[k]["verdict"]=="SUPPORTED",k)
    ck(H["H7_external_review"]["verdict"]=="BLOCKED","H7"); ck(rep["verdict"]=="DISAGREEMENT_AUDIT_SUPPORTED","verdict")
    p=rep["summaries"]["primary"]; ck(p["policies"]["NONE"]["false"]==5,"none"); ck(p["policies"]["RANDOM_5"]["false"]==2,"rand"); ck(p["policies"]["DISAGREE_5"]["false"]==0,"dis"); ck(p["policies"]["AUDIT_ALL"]["false"]==0,"all")
    try:
        from cryptography.hazmat.primitives import serialization
        body={k:v for k,v in man.items() if k!="signature"}; pub=serialization.load_pem_public_key((b/"E392A_PUBKEY.pem").read_bytes()); pub.verify(bytes.fromhex(man["signature"]),canon(body)); ck(True,"manifest")
    except Exception as ex: ck(False,"manifest",str(ex))
    files=sorted(p for p in b.rglob("*") if p.is_file() and p.name not in {"E392A_MANIFEST.json","E392A_SIGNED_BODY.json","E392A_VERIFICATION_RESULTS.json","E392A_TAMPER_RESULTS.json","MANIFEST.json","MERKLE_ROOT.txt","PUBLICATION.json","E392A_OMEGA_SEAL.json"} and "__pycache__" not in p.parts)
    leaves=sorted(sha(p.read_bytes()) for p in files)
    while len(leaves)>1:
        if len(leaves)%2: leaves.append(leaves[-1])
        leaves=[sha((leaves[i]+leaves[i+1]).encode()) for i in range(0,len(leaves),2)]
    ck(leaves[0]==man["merkle_root"],"merkle"); ck(not any(p.suffix==".py" and "verify" not in p.name and "tamper" not in p.name for p in files),"source"); ck(any(p.name=="verify_e392a_offline.py" for p in files),"verifier")
    print(f"E392-A offline verification: {CHECKS[0]-len(FAILS)}/{CHECKS[0]} checks passed")
    for f in FAILS[:10]: print("FAIL:",f)
    return 0 if not FAILS else 1
if __name__=="__main__": sys.exit(main(sys.argv[1] if len(sys.argv)>1 else "."))
