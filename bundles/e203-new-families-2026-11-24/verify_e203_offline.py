#!/usr/bin/env python3
"""E203 record verifier. No CAIN imports; engine source withheld."""
from __future__ import annotations
import hashlib,json,sys
from math import comb
from pathlib import Path
STATUS="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"; ENGINE={"engine.py","run.py","prereg.py"}
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":")).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(paths):
    leaves=sorted(sha(p.read_bytes()) for p in paths)
    if not leaves: return sha(b"")
    while len(leaves)>1:
        if len(leaves)%2: leaves.append(leaves[-1])
        leaves=[sha((leaves[i]+leaves[i+1]).encode()) for i in range(0,len(leaves),2)]
    return leaves[0]
def mc(child,parent):
    b=len(set(child)-set(parent)); c=len(set(parent)-set(child)); n=b+c
    p=sum(comb(n,k) for k in range(b,n+1))/(2**n) if n else 1.0
    return {"child_only":b,"parent_only":c,"n":n,"p_one_sided":p}
def main():
    B=Path(sys.argv[1] if len(sys.argv)>1 else "."); checks=[]
    def ck(n,ok,d=""): checks.append({"check":n,"ok":bool(ok),"detail":str(d)[:300]})
    man=json.loads((B/"E203_MANIFEST.json").read_text()); ck("status",man.get("status")==STATUS); ck("label",man.get("label")=="NOT_SUPPORTED")
    body={k:v for k,v in man.items() if k!="signature"}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man["signature"]),canon(body)); ck("signature",True)
    except Exception as ex: ck("signature",False,ex)
    files=man.get("files",{}); ck("files exist",all((B/k).exists() for k in files))
    bad=[k for k,h in files.items() if (B/k).exists() and sha((B/k).read_bytes())!=h]; ck("hashes",not bad,bad[:3])
    ck("merkle",merkle(sorted(B/k for k in files if (B/k).exists()))==man.get("merkle_root"))
    present={str(x.relative_to(B)) for x in B.rglob("*") if x.is_file() and "__pycache__" not in x.parts and x.suffix!=".pyc"}
    unlisted=sorted(present-set(files)-{"E203_MANIFEST.json","E203_SIGNED_BODY.json","E203_VERIFICATION_RESULTS.json","PUBLICATION.json","E203_OMEGA_SEAL.json"})
    ck("no unlisted",not unlisted,unlisted[:5]); ck("engine withheld",not any((B/n).exists() for n in ENGINE))
    pre=json.loads((B/"E203_PREREGISTRATION.json").read_text()); fr=json.loads((B/"E203_PREREGISTRATION_FREEZE.json").read_text())
    rep=json.loads((B/"E203_RUN_REPORT.json").read_text()); hyp=json.loads((B/"E203_HYPOTHESIS_RESULTS.json").read_text())
    ck("prereg hash",sha((B/"E203_PREREGISTRATION.json").read_bytes())==fr["preregistration_sha256"]); ck("freeze before run",fr["frozen_at"]<=rep["generated_at"])
    salts=json.loads((B/"E203_SALTS_REVEALED.json").read_text())["salts"]
    ck("salt commitments",{k:sha(bytes.fromhex(v)) for k,v in salts.items()}==pre["salt_commitments_sha256"])
    ck("salt master",sha(json.dumps({k:sha(bytes.fromhex(v)) for k,v in salts.items()},sort_keys=True).encode())==pre["salt_master_commitment_sha256"])
    tasks=json.loads((B/"E203_SEALED_TASKS.json").read_text())["sealed"]
    for f in ("D","E","F"):
        ck(f"{f} 48 tasks",len(tasks[f])==48); ck(f"{f} 200 probes",all(len(t["probe_inputs"])==200 for t in tasks[f]))
    for f in ("D","E","F"):
        fam=rep["families"][f]
        for g in range(1,5):
            st=mc(fam["rows4"][g]["sealed"],fam["rows4"][g-1]["sealed"]); rec=fam["steps_l4"][g-1]
            ck(f"{f} l4 step G{g}",st["child_only"]==rec["child_only"] and st["parent_only"]==rec["parent_only"])
    for i in range(4):
        b=sum(rep["families"][f]["steps_l4"][i]["child_only"] for f in ("D","E","F")); c=sum(rep["families"][f]["steps_l4"][i]["parent_only"] for f in ("D","E","F")); n=b+c
        p=sum(comb(n,k) for k in range(b,n+1))/(2**n) if n else 1.0
        ck(f"pooled l4 G{i+1}",b==rep["pooled_l4"][i]["child_only"] and c==rep["pooled_l4"][i]["parent_only"] and abs(p-rep["pooled_l4"][i]["p_one_sided"])<1e-15)
        b=sum(rep["families"][f]["steps_l2"][i]["child_only"] for f in ("D","E","F")); c=sum(rep["families"][f]["steps_l2"][i]["parent_only"] for f in ("D","E","F")); n=b+c
        p=sum(comb(n,k) for k in range(b,n+1))/(2**n) if n else 1.0
        ck(f"pooled l2 G{i+1}",b==rep["pooled_l2"][i]["child_only"] and c==rep["pooled_l2"][i]["parent_only"] and abs(p-rep["pooled_l2"][i]["p_one_sided"])<1e-15)
    final=set(); depth=set(); rnd=set(); frozen=set(); final2=set()
    for f in ("D","E","F"):
        r=rep["families"][f]; final|=set(r["final_l4"]); depth|=set(r["controls"]["depth4"]); rnd|=set(r["controls"]["random"]); frozen|=set(r["controls"]["frozen"]); final2|=set(r["final_l2"])
    h3=mc(final,depth); h4=mc(final,rnd); h5=mc(final,frozen); h7=mc(final2,depth)
    ck("H3 l4 beats depth4",h3["child_only"]>h3["parent_only"] and rep["hypotheses"]["H3"]["verdict"]=="SUPPORTED")
    ck("H4 random",h4["child_only"]>h4["parent_only"]); ck("H5 frozen",h5["child_only"]>h5["parent_only"])
    ck("H7 l2 loses",h7["child_only"]<=h7["parent_only"] and rep["hypotheses"]["H7"]["verdict"]=="NOT_SUPPORTED")
    ck("verdict supported",rep["verdict"]=="NOT_SUPPORTED" and hyp["hypotheses"]["H1"]["verdict"]=="SUPPORTED" and hyp["hypotheses"]["H2"]["verdict"]=="NOT_SUPPORTED")
    ck("no AGI",man.get("status")==STATUS)
    pub=B/"PUBLICATION.json"
    if pub.exists():
        pj=json.loads(pub.read_text()); ck("publication merkle",pj.get("merkle_root")==man.get("merkle_root")); ck("four surfaces",len(pj.get("surfaces",{}))==4)
    else: ck("pre-publication",True)
    ok=all(x["ok"] for x in checks); print(json.dumps({"checks":len(checks),"passed":sum(x["ok"] for x in checks),"ok":ok,"verification":"E203 record; engine source withheld; equal-search"}))
    for x in checks:
        if not x["ok"]: print("FAIL",x["check"],x["detail"])
    return 0 if ok else 1
if __name__=="__main__": sys.exit(main())
