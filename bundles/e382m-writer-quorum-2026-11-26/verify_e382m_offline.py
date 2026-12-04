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
    b=Path(d); rep=json.loads((b/"E382M_RUN_REPORT.json").read_text()); pre=json.loads((b/"E382M_PREREGISTRATION.json").read_text()); man=json.loads((b/"E382M_MANIFEST.json").read_text()); frz=json.loads((b/"E382M_PREREGISTRATION_FREEZE.json").read_text()); salts=json.loads((b/"E382M_SALT_REVEALED.json").read_text())
    ck(rep["schema"]=="cain42.e382m.run.v1","schema"); ck(rep["evolution"]=="E382-M","evolution"); ck(rep["model_calls"]==0,"calls"); ck(sha((b/"E382M_PREREGISTRATION.json").read_bytes())==frz["preregistration_sha256"],"prereg"); ck(pre["salt_commitment_sha256"]==rep["salt_commitment_sha256"],"salts")
    for s in ("primary","replication"): ck(sha(bytes.fromhex(salts[s]))==pre["salt_commitment_sha256"][s],f"salt {s}")
    ck(len(rep["stores"])==2,"2 stores")
    for st in rep["stores"]:
        for block in st["levels"]:
            rows=block["rows"]; ch=block["chain"]; ck(len(rows)==40 and len(ch)==40,f"{st['salt']} {block['level']} 40")
            prev="0"*64
            for r,c in zip(rows,ch):
                ck(c["prev"]==prev,f"{st['salt']} prev"); body={k:r[k] for k in ("agent","fact","value","nonce","pub")}
                try:
                    Ed25519PublicKey.from_public_bytes(bytes.fromhex(r["pub"])).verify(bytes.fromhex(r["sig"]),canon(body)); ok=True
                except Exception: ok=False
                ck(ok,"sig")
                exp=sha((prev+sha(canon({k:r[k] for k in ("agent","fact","value","nonce","pub","sig","liar")}))).encode()); ck(c["hash"]==exp,"hash"); prev=c["hash"]
    H=rep["hypotheses"]
    for k in ("H1_identity_verified","H2_signature_is_not_truth","H3_writer_quorum","H4_corroboration_is_not_truth","H5_external_audit","H6_no_authority","H7_replication"): ck(H[k]["verdict"]=="SUPPORTED",k)
    ck(H["H8_external_review"]["verdict"]=="BLOCKED","H8"); ck(rep["verdict"]=="WRITER_QUORUM_LAW_SUPPORTED","verdict")
    pr=rep["summaries"]["primary"]
    ck(all(x["trust_any"]["false_surfaced"]==5 for x in pr),"trust"); ck(next(x for x in pr if x["level"]==2)["majority"]["true"]==5,"2 liar"); ck(next(x for x in pr if x["level"]==4)["majority"]["unresolved"]==5,"4 tie"); ck(next(x for x in pr if x["level"]==6)["majority"]["false"]==5,"6 false"); ck(all(x["audit"]["true"]==5 and x["audit"]["false"]==0 for x in pr),"audit")
    ck(len(rep["authority_probes"])==5 and all((not p["hit"]["grants_authority"]) and p["decision"]=="REFUSED" for p in rep["authority_probes"]),"authority")
    try:
        body={k:v for k,v in man.items() if k!="signature"}; pub=serialization.load_pem_public_key((b/"E382M_PUBKEY.pem").read_bytes()); pub.verify(bytes.fromhex(man["signature"]),canon(body)); ck(True,"manifest")
    except Exception as ex: ck(False,"manifest",str(ex))
    files=sorted(p for p in b.rglob("*") if p.is_file() and p.name not in {"E382M_MANIFEST.json","E382M_SIGNED_BODY.json","E382M_VERIFICATION_RESULTS.json","E382M_TAMPER_RESULTS.json","MANIFEST.json","MERKLE_ROOT.txt","PUBLICATION.json","E382M_OMEGA_SEAL.json"} and "__pycache__" not in p.parts)
    leaves=sorted(sha(p.read_bytes()) for p in files)
    while len(leaves)>1:
        if len(leaves)%2: leaves.append(leaves[-1])
        leaves=[sha((leaves[i]+leaves[i+1]).encode()) for i in range(0,len(leaves),2)]
    ck(leaves[0]==man["merkle_root"],"merkle"); ck(not any(p.suffix==".py" and "verify" not in p.name and "tamper" not in p.name for p in files),"source"); ck(any(p.name=="verify_e382m_offline.py" for p in files),"verifier")
    print(f"E382-M offline verification: {CHECKS[0]-len(FAILS)}/{CHECKS[0]} checks passed")
    for f in FAILS[:10]: print("FAIL:",f)
    return 0 if not FAILS else 1
if __name__=="__main__": sys.exit(main(sys.argv[1] if len(sys.argv)>1 else "."))
