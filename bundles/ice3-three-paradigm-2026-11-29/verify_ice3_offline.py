#!/usr/bin/env python3
"""ICE-3 auditor: re-executes every sealed row, recomputes hypotheses, verifies manifest + memory chain."""
import hashlib, json, sys
from pathlib import Path
STATUS = "AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"; TENANT = "cain42-ice"

def sha(b): return hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
def merkle(v):
    l=sorted(v)
    while len(l)>1:
        if len(l)%2: l.append(l[-1])
        l=[sha((l[i]+l[i+1]).encode()) for i in range(0,len(l),2)]
    return l[0] if l else sha(b"")

def main():
    d=Path(sys.argv[1] if len(sys.argv)>1 else __file__).resolve()
    if d.is_file(): d=d.parent
    sys.path.insert(0,str(Path.cwd()))
    from cain.intelligence_compounding import tri as T
    checks=[]; bad=[]
    def chk(n,ok,det=""):
        checks.append({"check":n,"passed":bool(ok),"detail":det})
        if not ok: bad.append(n)
    man=json.loads((d/"MANIFEST.json").read_text())
    files={f["path"]:f["sha256"] for f in man["files"]}
    act={k:sha((d/k).read_bytes()) for k in files if (d/k).exists()}
    chk("01_hashes",all(act.get(k)==v for k,v in files.items()),f"{len(act)}/{len(files)}")
    chk("02_merkle",merkle(list(act.values()))==man["merkle_root"])
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"])).verify(bytes.fromhex(man["signature"]),canon({k:man[k] for k in ("schema","bundle","files","merkle_root","status_line")}))
        chk("03_sig",True)
    except Exception as e: chk("03_sig",False,str(e))
    rep=json.loads((d/"ICE3_RUN_REPORT.json").read_text())
    pre=json.loads((d/"ICE3_PREREGISTRATION.json").read_text())
    salts=json.loads((d/"ICE3_SALTS_REVEALED.json").read_text())
    chk("04_prereg",rep.get("prereg_sha256")==sha((d/"ICE3_PREREGISTRATION.json").read_bytes()))
    chk("05_salts",all(sha(salts[k].encode())==pre["salt_commitments"][k] for k in salts))
    chk("06_status",rep["status"]==STATUS)
    fams={f["id"]:f for f in T.FAMILIES}; mism=[]; cnt={}
    for sid,salt in salts.items():
        for fid,fo in rep["results"][sid]["families"].items():
            fam=fams[fid]
            for arm,ax in fo["arms"].items():
                cap=ax["cap"]; c=0
                for row in ax["sealed"]["rows"]:
                    cl,n,eqs=T.instance(salt,fam,row["tag"])
                    seed=int(hashlib.sha256((salt+cap+row["tag"]).encode()).hexdigest()[:8],16)
                    st,w,a=T.solve_cap(cap,cl,n,eqs,seed)
                    ok=st==row["status"] and (T.witness(cl,a) if st=="SAT" else True)
                    if not ok: mism.append(f"{sid}:{fid}:{arm}:{row['tag']}")
                    if row["correct"] and ok: c+=1
                cnt[f"{sid}:{fid}:{arm}"]=c
    chk("07_rows",not mism,f"{len(mism)} mismatches")
    chk("08_counts",all(cnt[f"{sid}:{fid}:{arm}"]==fo["arms"][arm]["sealed"]["solved"]
        for sid in salts for fid,fo in rep["results"][sid]["families"].items() for arm in fo["arms"]))
    def tot(sid,arm): return sum(r["arms"][arm]["sealed"]["solved"] for r in rep["results"][sid]["families"].values())
    def rows(sid,arm):
        o={}
        for fid,r in rep["results"][sid]["families"].items():
            for row in r["arms"][arm]["sealed"]["rows"]: o[f"{fid}:{row['tag']}"]=row["correct"]
        return o
    def cmp(a,b):
        bo=co=0
        for sid in salts:
            ra,rb=rows(sid,a),rows(sid,b)
            for t in ra:
                if ra[t] and not rb.get(t): bo+=1
                elif rb.get(t) and not ra[t]: co+=1
        return bo,co,T.mcnemar(bo,co)
    for key,a,b in (("H1_router_beats_dpll","LEARNED","FIXED_DPLL"),("H2_router_beats_walksat","LEARNED","FIXED_WALKSAT"),("H3_router_beats_gauss","LEARNED","FIXED_GAUSS")):
        bo,co,p=cmp(a,b); ok=sum(tot(s,a) for s in salts)>sum(tot(s,b) for s in salts) and p<0.05
        chk("09_"+key,(rep["hypotheses"][key]["verdict"]=="SUPPORTED")==ok,f"{bo}/{co} p={p:.6f}")
    near=all(tot(s,"LEARNED")>=tot(s,"ORACLE")-2 for s in salts)
    chk("10_H4",(rep["hypotheses"]["H4_router_near_oracle"]["verdict"]=="SUPPORTED")==near)
    exp=json.loads((d/"ICE3_MEMORY_EXPORT.json").read_text())
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        for sid,store in exp["stores"].items():
            pub={a:bytes.fromhex(h) for a,h in store["pubs"].items()}; prev=""; ok=True
            for e in store["entries"]:
                body=canon({k:e[k] for k in ("seq","tenant","agent","kind","key","value","prev","nonce","created_at","grants_authority","executable")})
                ok=e["prev"]==prev and e["tenant"]==TENANT and sha(e["prev"].encode()+body+bytes.fromhex(e["sig"]))==e["hash"]
                if ok:
                    try: Ed25519PublicKey.from_public_bytes(pub[e["agent"]]).verify(bytes.fromhex(e["sig"]),body)
                    except Exception: ok=False
                if not ok: break
                prev=e["hash"]
            chk(f"11_memory:{sid}",ok and len(store["entries"])>0,f"{len(store['entries'])} entries")
    except Exception as e: chk("11_memory",False,str(e))
    chk("12_no_models",rep.get("model_calls",0)==0)
    out={"schema":"cain42.ice3.audit.v1","checks":checks,"passed":sum(c["passed"] for c in checks),"total":len(checks),"ok":all(c["passed"] for c in checks)}
    print(json.dumps(out,indent=1)); return 0 if out["ok"] else 1
if __name__=="__main__": sys.exit(main())
