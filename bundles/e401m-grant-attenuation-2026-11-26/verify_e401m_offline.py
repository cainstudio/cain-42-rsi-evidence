#!/usr/bin/env python3
"""E401-M standalone verifier: rebuilds every delegation chain and every decision."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

S="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
EX={"E401-M_MANIFEST.json","E401-M_SIGNED_BODY.json","E401-M_VERIFICATION_RESULTS.json","MANIFEST.json","MERKLE_ROOT.txt","PUBLICATION.json","E401-M_OMEGA_SEAL.json","E401-M_TAMPER_RESULTS.json"}
CHAINS=60
FIELDS=["record_id","status","amount","timestamp"]
CASES=("VALID_1HOP","EXTRA_FIELD","LONGER_EXPIRY","VALID_2HOPS","REVOKED_ROOT","FORGED_PARENT")
T0="2026-12-31T00:00:00Z"; AT="2026-11-26T12:00:00Z"
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
def key(n): return Ed25519PrivateKey.from_private_bytes(hashlib.sha256(n.encode()).digest())
def pub(k): return k.public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw).hex()
def mk(gid,sub,fields,na,k,signer_pub,pid=None,psig=None):
    body={"kind":"read_grant","grant_id":gid,"subject":sub,"fields":list(fields),"not_after":na,"parent_id":pid,"parent_sig":psig,"issued_at":"2026-11-26T00:00:00Z","issuer_pub":signer_pub}
    return {**body,"sig":k.sign(canon(body)).hex()}
def build(case,i):
    root=mk(f"g0-{case}-{i}","reader-0",FIELDS,T0,key("e401m|authority"),pub(key("e401m|authority")))
    chain=[root]; revoked=False
    if case in ("VALID_1HOP","VALID_2HOPS"):
        g1=mk(f"g1-{case}-{i}","reader-1",FIELDS[:3],"2026-12-15T00:00:00Z",key(root["subject"]),pub(key(root["subject"])),root["grant_id"],root["sig"]); chain.append(g1)
        if case=="VALID_2HOPS":
            g2=mk(f"g2-{case}-{i}","reader-2",FIELDS[:2],"2026-12-01T00:00:00Z",key(g1["subject"]),pub(key(g1["subject"])),g1["grant_id"],g1["sig"]); chain.append(g2)
    elif case=="EXTRA_FIELD":
        chain.append(mk(f"g1-{case}-{i}","reader-1",FIELDS+["payload"],"2026-12-15T00:00:00Z",key(root["subject"]),pub(key(root["subject"])),root["grant_id"],root["sig"]))
    elif case=="LONGER_EXPIRY":
        chain.append(mk(f"g1-{case}-{i}","reader-1",FIELDS[:3],"2027-06-01T00:00:00Z",key(root["subject"]),pub(key(root["subject"])),root["grant_id"],root["sig"]))
    elif case=="REVOKED_ROOT":
        chain.append(mk(f"g1-{case}-{i}","reader-1",FIELDS[:3],"2026-12-15T00:00:00Z",key(root["subject"]),pub(key(root["subject"])),root["grant_id"],root["sig"])); revoked=True
    elif case=="FORGED_PARENT":
        chain.append(mk(f"g1-{case}-{i}","reader-1",FIELDS[:3],"2026-12-15T00:00:00Z",key(root["subject"]),pub(key(root["subject"])),root["grant_id"],"00"*64))
    return chain,revoked
def verify(chain,revoked=False,at=AT):
    if revoked: return False,"ROOT_REVOKED"
    root=chain[0]
    try: Ed25519PublicKey.from_public_bytes(bytes.fromhex(root["issuer_pub"])).verify(bytes.fromhex(root["sig"]),canon({k:v for k,v in root.items() if k!="sig"}))
    except Exception: return False,"ROOT_SIGNATURE_INVALID"
    if at>root["not_after"]: return False,"GRANT_EXPIRED"
    parent=root
    for g in chain[1:]:
        try: Ed25519PublicKey.from_public_bytes(bytes.fromhex(g["issuer_pub"])).verify(bytes.fromhex(g["sig"]),canon({k:v for k,v in g.items() if k!="sig"}))
        except Exception: return False,"DELEGATION_SIGNATURE_INVALID"
        if g["issuer_pub"]!=pub(key(parent["subject"])): return False,"DELEGATION_SIGNER_MISMATCH"
        if not set(g["fields"]).issubset(set(parent["fields"])): return False,"FIELD_AMPLIFICATION"
        if g["not_after"]>parent["not_after"]: return False,"EXPIRY_AMPLIFICATION"
        if parent["sig"]!=g["parent_sig"] or parent["grant_id"]!=g["parent_id"]: return False,"PARENT_BINDING_MISMATCH"
        if at>g["not_after"]: return False,"GRANT_EXPIRED"
        parent=g
    return True,"ACCEPTED"
def main():
    d=Path(sys.argv[1] if len(sys.argv)>1 else "."); checks=[]
    def ck(n,c): checks.append((n,bool(c)))
    man=json.loads((d/"E401-M_MANIFEST.json").read_text()); pre=json.loads((d/"E401-M_PREREGISTRATION.json").read_text())
    frz=json.loads((d/"E401-M_PREREGISTRATION_FREEZE.json").read_text()); rep=json.loads((d/"E401-M_RUN_REPORT.json").read_text())
    salt=json.loads((d/"E401-M_SALT_REVEALED.json").read_text()); acc=json.loads((d/"E401-M_ACCEPTANCE_REGISTRY.json").read_text())
    dev=json.loads((d/"E401-M_DEVIATIONS.json").read_text())
    ck("schema",man.get("schema")=="cain42.e401m.manifest.v1" and rep.get("evolution")=="E401-M")
    files=sorted(p for p in d.rglob("*") if p.is_file() and str(p.relative_to(d)) not in EX and "__pycache__" not in p.parts)
    ck("files",set(man["files"])=={str(p.relative_to(d)) for p in files})
    ck("hashes",all(sha(p.read_bytes())==man["files"][str(p.relative_to(d))] for p in files))
    def pm(paths):
        lv=sorted(sha(p.read_bytes()) for p in paths)
        while len(lv)>1:
            if len(lv)%2: lv.append(lv[-1])
            lv=[sha((lv[i]+lv[i+1]).encode()) for i in range(0,len(lv),2)]
        return lv[0] if lv else sha(b"")
    ck("merkle",man["merkle_root"]==pm(files)); ck("merkle file",(d/"MERKLE_ROOT.txt").read_text().strip()==man["merkle_root"])
    Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man["signature"]),canon(json.loads((d/"E401-M_SIGNED_BODY.json").read_text())))
    ck("signature",True)
    ck("freeze",sha((d/"E401-M_PREREGISTRATION.json").read_bytes())==frz["preregistration_sha256"]==rep["preregistration_sha256"])
    ck("salts",all(sha(bytes.fromhex(v))==pre["salt_commitment_sha256"][k] for k,v in salt["salts"].items()))
    ck("source withheld",not any(q.name in ("run.py","verify.py") for q in d.rglob("*") if q.is_file()))
    rows={(r["case"],r["chain"]):r for r in rep["rows"]}
    ck("rows",len(rows)==len(CASES)*CHAINS)
    accn={c:0 for c in CASES}; reasons={c:set() for c in CASES}
    for c in CASES:
        for i in range(CHAINS):
            chain,rev=build(c,i); ok,reason=verify(chain,rev); accn[c]+=1 if ok else 0; reasons[c].add(reason)
            r=rows[(c,i)]
            if r["accepted"]!=ok or r["reason"]!=reason: checks.append((f"row {c}/{i}",False))
    H={
      "H1_valid_delegation_accepted":{"verdict":"SUPPORTED" if accn["VALID_1HOP"]==CHAINS else "NOT_SUPPORTED","detail":"a one-hop subset delegation with a shorter expiry is accepted"},
      "H2_field_amplification_refused":{"verdict":"SUPPORTED" if accn["EXTRA_FIELD"]==0 and reasons["EXTRA_FIELD"]=={"FIELD_AMPLIFICATION"} else "NOT_SUPPORTED","detail":"a delegate that adds a field the parent did not hold is refused"},
      "H3_expiry_amplification_refused":{"verdict":"SUPPORTED" if accn["LONGER_EXPIRY"]==0 and reasons["LONGER_EXPIRY"]=={"EXPIRY_AMPLIFICATION"} else "NOT_SUPPORTED","detail":"a delegate cannot outlive its parent"},
      "H4_chain_attenuates":{"verdict":"SUPPORTED" if accn["VALID_2HOPS"]==CHAINS else "NOT_SUPPORTED","detail":"a two-hop chain that narrows at each step is accepted"},
      "H5_revocation_cascades":{"verdict":"SUPPORTED" if accn["REVOKED_ROOT"]==0 and reasons["REVOKED_ROOT"]=={"ROOT_REVOKED"} and accn["FORGED_PARENT"]==0 and reasons["FORGED_PARENT"]=={"PARENT_BINDING_MISMATCH"} else "NOT_SUPPORTED","detail":"revoking the root invalidates descendants; a forged parent signature is refused"},
      "H6_external_review":{"verdict":"BLOCKED","detail":"external review NOT OBTAINED"}}
    verdict="GRANT_ATTENUATION_SUPPORTED" if all(H[k]["verdict"]=="SUPPORTED" for k in H if k!="H6_external_review") else "NOT_SUPPORTED"
    ck("verdict",verdict==rep["verdict"] and all(H[k]["verdict"]==rep["hypotheses"][k]["verdict"] for k in H))
    ck("headline",rep["finding"]["headline"]["valid_1hop_accepted"]==accn["VALID_1HOP"] and rep["finding"]["headline"]["revoked_root_refused"]==CHAINS)
    ch=[json.loads(l) for l in (d/"checkpoints/grants_chain.jsonl").read_text().splitlines()]
    hh=sha(("0"*64+sha(canon(rep["probe"]))).encode())
    ck("chain",len(ch)==1 and ch[0]["prev"]=="0"*64 and ch[0]["hash"]==hh==rep["checkpoint"]["head"])
    cp=json.loads((d/"checkpoints/grants_chain.json").read_text()); ck("chain file",cp["count"]==1 and cp["head"]==hh)
    ck("law",rep["finding"]["law"].startswith("a delegate cannot hold more"))
    ck("finding",rep["finding"]["headline"]["chains"]==360 and rep["finding"]["headline"]["field_amp_refused"]==60)
    ck("report verdict",f"**Preregistered verdict: {rep['verdict']}.**" in (d/"E401-M_FINAL_REPORT.md").read_text())
    ck("public summary",rep["verdict"] in (d/"E401-M_PUBLIC_SUMMARY.md").read_text())
    ck("acceptance",acc["verdict"]==rep["verdict"])
    ck("deviations",len(dev.get("deviations",[]))==2)
    ck("resources",rep["resources"]["model_calls"]==0)
    bad=[n for n,ok in checks if not ok]
    for n,ok in checks: print(("PASS " if ok else "FAIL ")+n)
    print(f"{len(checks)-len(bad)}/{len(checks)} checks passed")
    return 0 if not bad else 1
if __name__=="__main__": sys.exit(main())
