#!/usr/bin/env python3
"""Standalone E401 verifier — stdlib only, imports no CAIN code."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
FAILS=[]; CHECKS=[0]
EPOCHS=12; ROTATE_EVERY=4; POLICIES=("NO_ROTATION","NO_LINK","LINKED","LINKED_REVOKE")
def ck(c,n,d=""):
    CHECKS[0]+=1
    if not c: FAILS.append(f"{n}: {d}")
def sha(b): return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def cell(p):
    tr=0 if p=="NO_ROTATION" else (EPOCHS//ROTATE_EVERY-1)
    full=p!="NO_LINK"; breaks=[] if full else [ROTATE_EVERY+1,2*ROTATE_EVERY+1]
    old=p=="LINKED_REVOKE"
    return {"epochs":EPOCHS,"transitions":tr,"full_chain":full,"breaks":breaks,
            "attacks":{"FORGE_EPOCH_OLD":{"applicable":p!="NO_ROTATION","rejected":old},
                       "TRANSITION_ONE_SIG":{"applicable":p in ("LINKED","LINKED_REVOKE"),"rejected":p in ("LINKED","LINKED_REVOKE")},
                       "STRIP_TRANSITION":{"applicable":p in ("LINKED","LINKED_REVOKE"),"rejected":p in ("LINKED","LINKED_REVOKE")},
                       "FORGE_WITH_SINGLE_KEY":{"applicable":p=="NO_ROTATION","rejected":False}}}
def summarize_metric(insts,p,kk):
    if kk=="transitions": return insts[0]["policies"][p]["transitions"]
    if kk=="full_chain": return sum(1 for x in insts if x["policies"][p]["full_chain"])/len(insts)
    return sum(len(x["policies"][p]["breaks"]) for x in insts)/len(insts)
def main(d):
    b=Path(d); rep=json.loads((b/"E401_RUN_REPORT.json").read_text()); pre=json.loads((b/"E401_PREREGISTRATION.json").read_text())
    man=json.loads((b/"E401_MANIFEST.json").read_text()); frz=json.loads((b/"E401_PREREGISTRATION_FREEZE.json").read_text())
    salts=json.loads((b/"E401_SALT_REVEALED.json").read_text()); dev=json.loads((b/"E401_DEVIATIONS.json").read_text())
    ck(rep["schema"]=="cain42.e401.run.v1","schema"); ck(rep["evolution"]=="E401","evolution")
    ck(rep["model_calls"]==0 and rep["api_spend_usd"]==0.0 and rep["weights_changed"]==0,"zero resources")
    ck(sha((b/"E401_PREREGISTRATION.json").read_bytes())==frz["preregistration_sha256"],"prereg freeze hash")
    ck(pre["salt_commitment_sha256"]==rep["salt_commitment_sha256"],"salt carried")
    for s in ("primary","replication"):
        ck(sha(bytes.fromhex(salts[s]))==pre["salt_commitment_sha256"][s],f"salt {s}"); ck(len(bytes.fromhex(salts[s]))==32,f"salt {s} len")
    ck(dev.get("deviations")==[],"no deviations")
    insts=rep["instances"]; ck(len(insts)==24,"24",len(insts)); ck(sum(1 for x in insts if x["salt"]=="primary")==12,"12 primary"); ck(sum(1 for x in insts if x["salt"]=="replication")==12,"12 replication")
    for x in insts:
        ck(set(x["policies"])==set(POLICIES),f"{x['id']} policies")
        for p in POLICIES: ck(x["policies"][p]==cell(p),f"{x['id']} {p}")
    def ev(lst,sel):
        n=len(lst)
        h1=sum(1 for x in lst if x["policies"]["NO_ROTATION"]["full_chain"] and not x["policies"]["NO_ROTATION"]["attacks"]["FORGE_WITH_SINGLE_KEY"]["rejected"])
        h2=sum(1 for x in lst if not x["policies"]["NO_LINK"]["full_chain"] and len(x["policies"]["NO_LINK"]["breaks"])==2)
        h3=sum(1 for x in lst if x["policies"]["LINKED"]["full_chain"] and x["policies"]["LINKED"]["transitions"]==2)
        h4=sum(1 for x in lst if x["policies"]["LINKED_REVOKE"]["attacks"]["FORGE_EPOCH_OLD"]["rejected"] and not x["policies"]["LINKED"]["attacks"]["FORGE_EPOCH_OLD"]["rejected"])
        h5=sum(1 for x in lst if all(x["policies"][p]["attacks"][a]["rejected"] for p in ("LINKED","LINKED_REVOKE") for a in ("TRANSITION_ONE_SIG","STRIP_TRANSITION")))
        h8=sum(1 for x in lst if (sel in x["policies"] and x["policies"][sel]["full_chain"] and x["policies"][sel]["attacks"]["FORGE_EPOCH_OLD"]["rejected"]
              and x["policies"][sel]["transitions"]==min(x["policies"][p2]["transitions"] for p2 in POLICIES if x["policies"][p2]["full_chain"] and x["policies"][p2]["attacks"]["FORGE_EPOCH_OLD"]["rejected"])))
        return {"H1_no_rotation_is_forgeable":("SUPPORTED" if h1==n else "NOT_SUPPORTED",h1),
                "H2_rotation_without_link_breaks":("SUPPORTED" if h2==n else "NOT_SUPPORTED",h2),
                "H3_linked_rotation_verifies":("SUPPORTED" if h3==n else "NOT_SUPPORTED",h3),
                "H4_revocation_stops_the_old_key":("SUPPORTED" if h4==n else "NOT_SUPPORTED",h4),
                "H5_partial_transitions_rejected":("SUPPORTED" if h5==n else "NOT_SUPPORTED",h5),
                "H8_dev_selection":("SUPPORTED" if (sel=="LINKED_REVOKE" and h8==n) else "NOT_SUPPORTED",h8)}
    prim=[x for x in insts if x["salt"]=="primary"]; repl=[x for x in insts if x["salt"]=="replication"]
    for label,lst in (("primary",prim),("replication",repl)):
        for k,(v,_) in ev(lst,rep["selection"]["selected"]).items():
            got=rep["hypotheses" if label=="primary" else "replication_hypotheses"][k]["verdict"]; ck(got==v,f"{label} {k}",f"{got} vs {v}")
    ok=all(v=="SUPPORTED" for k,(v,_) in ev(prim,rep["selection"]["selected"]).items()); rk=all(v=="SUPPORTED" for k,(v,_) in ev(repl,rep["selection"]["selected"]).items())
    ck(rep["verdict"]==("EPOCH_KEY_CONTINUITY_SUPPORTED" if (ok and rk) else "NOT_SUPPORTED"),"pooled")
    ck(rep["replication_verdict"]==("SUPPORTED" if rk else "NOT_SUPPORTED"),"replication")
    ck(rep["hypotheses"]["H6_replication"]["verdict"]==("SUPPORTED" if rk else "NOT_SUPPORTED"),"H6"); ck(rep["hypotheses"]["H7_external_review"]["verdict"]=="BLOCKED","H7")
    for x in rep["dev_instances"]:
        for p in POLICIES: ck(x["policies"][p]==cell(p),f"dev {x['id']} {p}")
    for p in POLICIES:
        for kk in ("transitions","full_chain","breaks_mean"):
            ck(abs(rep["summaries"]["all"][p][kk]-summarize_metric(insts,p,kk))<1e-12,f"summary {p} {kk}")
        for at in ("FORGE_EPOCH_OLD","TRANSITION_ONE_SIG","STRIP_TRANSITION","FORGE_WITH_SINGLE_KEY"):
            ck(abs(rep["summaries"]["all"][p]["attacks"][at]-sum(1 for x in insts if x["policies"][p]["attacks"][at]["rejected"])/len(insts))<1e-12,f"summary {p} {at}")
    devcell=rep["dev_instances"][0]["policies"]
    rows=[{"policy":p,"transitions":devcell[p]["transitions"],"full_chain":devcell[p]["full_chain"],"old_key_rejected":devcell[p]["attacks"]["FORGE_EPOCH_OLD"]["rejected"]} for p in POLICIES]
    pub={c["policy"]:c for c in rep["selection"]["candidates"]}
    for r in rows: ck(pub[r["policy"]]==r,f"candidate {r['policy']}")
    elig=[r for r in rows if r["full_chain"] and r["old_key_rejected"]]; elig.sort(key=lambda r:(r["transitions"],POLICIES.index(r["policy"])))
    ck(elig[0]["policy"]==rep["selection"]["selected"],"selection")
    prev="0"*64
    for i,x in enumerate(insts):
        hh=sha((prev+sha(canon(x))).encode()); ck(rep["chain"][i]["prev"]==prev and rep["chain"][i]["hash"]==hh,f"chain {i}"); prev=hh
    ck(man["merkle_root"]==(b/"MERKLE_ROOT.txt").read_text().strip(),"merkle file"); files=man["files"]; leaves=sorted(files.values())
    while len(leaves)>1:
        if len(leaves)%2: leaves.append(leaves[-1])
        leaves=[sha((leaves[i]+leaves[i+1]).encode()) for i in range(0,len(leaves),2)]
    ck(leaves[0]==man["merkle_root"],"merkle"); [ck((b/r).exists() and sha((b/r).read_bytes())==d,f"digest {r}") for r,d in files.items()]
    body={k:v for k,v in man.items() if k!="signature"}
    try:
        from cryptography.hazmat.primitives import serialization
        serialization.load_pem_public_key((b/"E401_PUBKEY.pem").read_bytes()).verify(bytes.fromhex(man["signature"]),canon(body)); ck(True,"signature")
    except Exception as e: ck(False,"signature",str(e)[:100])
    ck(man["headline"]["verdict"]==rep["verdict"],"headline"); ck(man["headline"]["model_calls"]==0,"calls"); ck(man["headline"]["external_review"]=="NOT_OBTAINED","ext")
    disk={str(p.relative_to(b)) for p in b.rglob("*") if p.is_file() and str(p.relative_to(b)) not in {"E401_MANIFEST.json","E401_SIGNED_BODY.json","E401_TAMPER_RESULTS.json","E401_VERIFICATION_RESULTS.json","MANIFEST.json","MERKLE_ROOT.txt","PUBLICATION.json","E401_OMEGA_SEAL.json"} and "__pycache__" not in p.parts and not p.name.endswith(("-wal","-shm"))}
    ck(disk==set(files),"unlisted"); ck(not any(p.name=="run.py" for p in b.rglob("*")),"no source")
    print(f"{CHECKS[0]-len(FAILS)}/{CHECKS[0]} checks passed")
    if FAILS:
        for f in FAILS[:30]: print("FAIL",f)
        return 1
    return 0
if __name__=="__main__": sys.exit(main(sys.argv[1]))
