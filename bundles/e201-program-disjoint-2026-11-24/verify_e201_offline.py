#!/usr/bin/env python3
"""Standalone E201 record verifier. No CAIN imports; engine source withheld; record-level."""
from __future__ import annotations
import hashlib, json, sys
from math import comb
from pathlib import Path
STATUS="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"
ENGINE={"engine.py","run.py","prereg.py"}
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
    man=json.loads((B/"E201_MANIFEST.json").read_text())
    ck("status",man.get("status")==STATUS); ck("label",man.get("label")=="PARTIAL_TWO_STEPS_DEPTH4_DOMINATES")
    body={k:v for k,v in man.items() if k!="signature"}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man["signature"]),canon(body)); ck("signature",True)
    except Exception as ex: ck("signature",False,ex)
    files=man.get("files",{}); ck("files exist",all((B/k).exists() for k in files))
    bad=[k for k,h in files.items() if (B/k).exists() and sha((B/k).read_bytes())!=h]; ck("hashes",not bad,bad[:3])
    ck("merkle",merkle(sorted(B/k for k in files if (B/k).exists()))==man.get("merkle_root"))
    present={str(x.relative_to(B)) for x in B.rglob("*") if x.is_file() and "__pycache__" not in x.parts and x.suffix!=".pyc"}
    unlisted=sorted(present-set(files)-{"E201_MANIFEST.json","E201_SIGNED_BODY.json","E201_VERIFICATION_RESULTS.json","PUBLICATION.json","E201_OMEGA_SEAL.json","E201_RUN_REPORT_ORIGINAL.json"})
    ck("no unlisted",not unlisted,unlisted[:5]); ck("engine withheld",not any((B/n).exists() for n in ENGINE))
    ck("errata present",(B/"E201_ERRATA.md").exists())
    pre=json.loads((B/"E201_PREREGISTRATION.json").read_text()); fr=json.loads((B/"E201_PREREGISTRATION_FREEZE.json").read_text())
    rep=json.loads((B/"E201_RUN_REPORT.json").read_text()); hyp=json.loads((B/"E201_HYPOTHESIS_RESULTS.json").read_text())
    ck("prereg hash",sha((B/"E201_PREREGISTRATION.json").read_bytes())==fr["preregistration_sha256"])
    ck("freeze before run",fr["frozen_at"]<=rep["generated_at"])
    salts=json.loads((B/"E201_SALTS_REVEALED.json").read_text())["salts"]
    ck("salt commitments",{k:sha(bytes.fromhex(v)) for k,v in salts.items()}==pre["salt_commitments_sha256"])
    ck("salt master",sha(json.dumps({k:sha(bytes.fromhex(v)) for k,v in salts.items()},sort_keys=True).encode())==pre["salt_master_commitment_sha256"])
    tasks=json.loads((B/"E201_SEALED_TASKS.json").read_text())["sealed"]
    for f in ("A","B","C"):
        ck(f"{f} 48 tasks",len(tasks[f])==48,len(tasks[f])); ck(f"{f} 200 probes",all(len(t["probe_inputs"])==200 for t in tasks[f]))
    for f in ("A","B","C"):
        fam=rep["families"][f]; rows=fam["rows"];
        ck(f"{f} rows",len(rows)==5)
        for g in range(1,5):
            st=mc(rows[g]["sealed"],rows[g-1]["sealed"]); rec=fam["steps"][g-1]
            ck(f"{f} step G{g}",st["child_only"]==rec["child_only"] and st["parent_only"]==rec["parent_only"] and abs(st["p_one_sided"]-rec["p_one_sided"])<1e-15)
        ck(f"{f} controls",all(k in fam["controls"] for k in ("frozen","depth4","random","twox")))
    # pooled
    pooled=[]
    for i in range(4):
        b=sum(rep["families"][f]["steps"][i]["child_only"] for f in ("A","B","C")); c=sum(rep["families"][f]["steps"][i]["parent_only"] for f in ("A","B","C")); n=b+c
        p=sum(comb(n,k) for k in range(b,n+1))/(2**n) if n else 1.0; pooled.append({"child_only":b,"parent_only":c,"p_one_sided":p})
    ck("pooled G1",pooled[0]["child_only"]==rep["pooled_steps"][0]["child_only"] and abs(pooled[0]["p_one_sided"]-rep["pooled_steps"][0]["p_one_sided"])<1e-15)
    ck("pooled G2",pooled[1]["child_only"]==rep["pooled_steps"][1]["child_only"] and abs(pooled[1]["p_one_sided"]-rep["pooled_steps"][1]["p_one_sided"])<1e-15)
    final=set(); depth=set(); rnd=set(); frozen=set()
    for f in ("A","B","C"):
        final|=set(rep["families"][f]["final_solved"]); depth|=set(rep["families"][f]["controls"]["depth4"]); rnd|=set(rep["families"][f]["controls"]["random"]); frozen|=set(rep["families"][f]["controls"]["frozen"])
    h3=mc(final,depth); h4=mc(final,rnd); h5=mc(final,frozen)
    ck("H3 depth4 dominates",h3["child_only"]==rep["controls"]["final_vs_depth4"]["child_only"] and h3["parent_only"]==rep["controls"]["final_vs_depth4"]["parent_only"] and h3["p_one_sided"]>0.05)
    ck("H4 random",h4["child_only"]>h4["parent_only"]); ck("H5 frozen",h5["child_only"]>h5["parent_only"])
    ck("verdict partial",rep["verdict"]=="PARTIAL_TWO_STEPS" and hyp["hypotheses"]["H3"]["verdict"]=="NOT_SUPPORTED" and hyp["hypotheses"]["H1"]["verdict"]=="SUPPORTED")
    ck("dev-only",hyp["hypotheses"]["H6"]["verdict"]=="SUPPORTED")
    ck("no AGI",man.get("status")==STATUS)
    pub=B/"PUBLICATION.json"
    if pub.exists():
        pj=json.loads(pub.read_text()); ck("publication merkle",pj.get("merkle_root")==man.get("merkle_root")); ck("four surfaces",len(pj.get("surfaces",{}))==4)
    else: ck("pre-publication",True)
    ok=all(x["ok"] for x in checks)
    print(json.dumps({"checks":len(checks),"passed":sum(x["ok"] for x in checks),"ok":ok,"verification":"E201 record; engine source withheld; depth-4 control"}))
    for x in checks:
        if not x["ok"]: print("FAIL",x["check"],x["detail"])
    return 0 if ok else 1
if __name__=="__main__": sys.exit(main())
