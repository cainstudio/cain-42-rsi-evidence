#!/usr/bin/env python3
"""HPX-1 standalone verifier: recomputes every cell, router, hypothesis and the verdict from
the shipped per-question rows. Imports no CAIN code."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
import numpy as np
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
STATUS="AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL"
FAMILIES=("combo_a","unseen_b"); TOL=0.005; MIN_WORK_CUT=0.10; MIN_HEADROOM=0.08
BASE=0; FULL=7; NSETS=8
SETS=((),("percent",),("reorder",),("synonym",),("percent","reorder"),("synonym","percent"),("synonym","reorder"),("synonym","percent","reorder"))
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(fs):
    l=sorted(sha(p.read_bytes()) for p in fs)
    while len(l)>1:
        if len(l)%2: l.append(l[-1])
        l=[sha((l[i]+l[i+1]).encode()) for i in range(0,len(l),2)]
    return l[0] if l else sha(b"")
def split_for(rows,salt):
    st=sorted({r["story"] for r in rows}); bit=int.from_bytes(hashlib.sha256(f"{salt}|hpx-split".encode()).digest()[:4],"big")%2
    dev={s for i,s in enumerate(st) if i%2==bit}; return dev,set(st)-dev
def lcb(p,n,z=1.6449): return p-z*(p*(1-p)/max(n,1))**0.5
def cell(rows,salt):
    dev,ev=split_for(rows,salt); dv=[r for r in rows if r["story"] in dev]; es=[r for r in rows if r["story"] in ev]
    def by(rs):
        o={}
        for r in rs: o.setdefault(r["qtype"],[]).append(r)
        return o
    dt,et=by(dv),by(es)
    per={}
    for qt,rs in dt.items():
        accs=[np.mean([r["ok"][i] for r in rs]) for i in range(NSETS)]; b=max(accs)
        per[qt]=FULL if accs[FULL]>=b-1e-12 else int(np.argmax(accs))
    hy={}
    for qt,rs in dt.items():
        n=len(rs); fl=lcb(float(np.mean([r["ok"][FULL] for r in rs])),n); bi,bl=FULL,fl
        for i in range(NSETS):
            l=lcb(float(np.mean([r["ok"][i] for r in rs])),n)
            if l>bl+1e-12: bi,bl=i,l
        hy[qt]=bi
    inert=sorted(qt for qt,rs in dt.items() if all(all(r["pred"][i]==r["pred"][BASE] for i in range(NSETS)) for r in rs))
    def acc(p):
        vals=[]
        for r in es:
            if p=="BASE": vals.append(r["ok"][BASE])
            elif p=="FULL": vals.append(r["ok"][FULL])
            elif p=="PERTYPE": vals.append(r["ok"][per[r["qtype"]]])
            elif p=="HYBRID": vals.append(r["ok"][hy[r["qtype"]]])
            elif p=="MAJORITY":
                a=r["pred"]; f=a[FULL]; v={}
                for x in a: v[x]=v.get(x,0)+1
                top=max(v.values()); win=[x for x,c in v.items() if c==top]
                vals.append(int((f if f in win else win[0])==r["truth"]))
            elif p=="ORACLE": vals.append(max(r["ok"]))
        return float(np.mean(vals))
    def apps(p):
        n=len(es)
        if p in ("BASE","ORACLE"): return 0.0
        if p=="FULL": return 1.0
        if p in ("PERTYPE","HYBRID"):
            t=per if p=="PERTYPE" else hy
            return sum(1 for r in es if t[r["qtype"]]!=BASE)/n
        if p=="MAJORITY": return 1.0
        return 1.0
    pol={p:{"accuracy":round(acc(p),6),"applications":round(apps(p),6)} for p in ("BASE","FULL","PERTYPE","HYBRID","MAJORITY","ORACLE")}
    pol["INERT_SKIP"]={"accuracy":round(float(np.mean([r["ok"][BASE] if r["qtype"] in inert else r["ok"][FULL] for r in es])),6),
                       "applications":round(sum(1 for r in es if r["qtype"] not in inert)/len(es),6)}
    headroom=pol["ORACLE"]["accuracy"]-pol["FULL"]["accuracy"]
    table={}
    for qt,rs in sorted(et.items()):
        a={str(SETS[i]):round(float(np.mean([r["ok"][i] for r in rs])),6) for i in range(NSETS)}
        table[qt]={"n":len(rs),"per_set_accuracy":a,"best_set":int(np.argmax([a[str(SETS[i])] for i in range(NSETS)])),
                   "full_accuracy":a[str(SETS[FULL])]}
    return {"policies":pol,"pertype_choice":per,"hybrid_choice":hy,"inert":inert,"headroom":round(headroom,6),
            "dev_stories":len(dev),"eval_stories":len(ev),"eval_questions":len(es),"qtype_table":table,"salt":salt}
def main():
    root=Path(sys.argv[1] if len(sys.argv)>1 else ".").resolve(); ck,fail=[],[]
    def check(n,ok,d=""):
        ck.append({"check":n,"ok":bool(ok),"detail":str(d)[:240]})
        if not ok: fail.append(n)
    pre=json.loads((root/"HPX_PREREGISTRATION.json").read_text()); frz=json.loads((root/"HPX_ENGINE_FREEZE.json").read_text())
    rd=json.loads((root/"HPX_ROWS.json").read_text()); rep=json.loads((root/"HPX_RUN_REPORT.json").read_text())
    rev=json.loads((root/"SALTS.revealed.json").read_text()); man=json.loads((root/"MANIFEST.json").read_text())
    body={k:v for k,v in pre.items() if k!="prereg_sha256"}
    check("prereg hash",sha(canon(body))==pre["prereg_sha256"])
    check("freeze binds prereg",frz["prereg_sha256"]==pre["prereg_sha256"])
    check("report/rows bind prereg",rep["prereg_sha256"]==pre["prereg_sha256"]==rd["prereg_sha256"])
    check("report/rows bind engine",rep["engine_sha256"]==frz["files"]==rd["engine_sha256"]==pre["engine_files"])
    check("sealed",rep.get("sealed") is True and rd.get("sealed") is True)
    salts=rev["salts"]; check("salt commitment",sha(json.dumps(salts).encode())==pre["salt_commitment"])
    check("salts used",rd["design"]["salts"]==salts==rep["design"]["salts"])
    if fail:
        print(json.dumps({"checks":len(ck),"passed":sum(x["ok"] for x in ck),"failed":fail},indent=1)); return 1
    cells={}
    for fam in FAMILIES:
        rows=rd["rows"][fam]; check(f"row count {fam}",len(rows)==10560)
        check(f"eight outcomes {fam}",all(len(r["ok"])==NSETS and all(x in (0,1) for x in r["ok"]) for r in rows))
        for salt in salts: cells[f"{fam}|{salt}"]=cell(rows,salt)
    mism=[]
    for k,v in cells.items():
        if k not in rep["cells"] or json.dumps(v,sort_keys=True,default=float)!=json.dumps(rep["cells"][k],sort_keys=True,default=float): mism.append(k)
    check("every cell recomputes",not mism,mism[:4])
    s1,s2=salts; hy={}
    hy["H1_no_deployable_router_beats_full"]=all(cells[f"{f}|{s1}"]["policies"][p]["accuracy"]<=cells[f"{f}|{s1}"]["policies"]["FULL"]["accuracy"]+TOL for f in FAMILIES for p in ("PERTYPE","HYBRID","MAJORITY","INERT_SKIP"))
    hy["H2_real_per_question_headroom"]=all(cells[f"{f}|{s1}"]["headroom"]>=MIN_HEADROOM for f in FAMILIES)
    hy["H3_inert_skip_saves_without_loss"]=all(cells[f"{f}|{s1}"]["policies"]["INERT_SKIP"]["applications"]<=1-MIN_WORK_CUT and cells[f"{f}|{s1}"]["policies"]["INERT_SKIP"]["accuracy"]>=cells[f"{f}|{s1}"]["policies"]["FULL"]["accuracy"]-TOL for f in FAMILIES)
    hy["H4_replicated_on_salt2"]=all(cells[f"{f}|{s2}"]["policies"][p]["accuracy"]<=cells[f"{f}|{s2}"]["policies"]["FULL"]["accuracy"]+TOL for f in FAMILIES for p in ("PERTYPE","HYBRID","MAJORITY","INERT_SKIP")) and all(cells[f"{f}|{s2}"]["headroom"]>=MIN_HEADROOM for f in FAMILIES)
    for k,v in hy.items(): check(k,rep["hypotheses"][k]["supported"]==bool(v),v)
    verdict="HEADROOM_MEASURED_POLICY_SELECTION_UNREACHABLE" if all(hy.values()) else "NOT_SUPPORTED"
    check("verdict",rep["verdict"]==verdict==rd["verdict"])
    check("counts",rep["hypotheses_supported"]==sum(hy.values()) and rep["hypotheses_total"]==len(hy))
    check("status",rep["status"]==STATUS==pre["status"])
    check("no model calls",rep.get("model_calls")==0 and man.get("model_calls")==0)
    check("external review not claimed",rep.get("external_review")=="NOT_OBTAINED")
    files=sorted(p for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.name not in ("MANIFEST.json","MERKLE_ROOT.txt","VERIFICATION_RESULTS.json","TAMPER_RESULTS.json"))
    mb={k:man[k] for k in ("schema","study","status","name","created_at","verifier","pubkey_ed25519","files","merkle_root","engine_withheld","external_review","model_calls")}
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man["signature"]),canon(mb)); check("manifest signature",True)
    except Exception: check("manifest signature",False)
    check("file hashes",all(man["files"].get(str(p.relative_to(root)))==sha(p.read_bytes()) for p in files))
    check("manifest set",sorted(man["files"])==sorted(str(p.relative_to(root)) for p in files))
    check("merkle",man["merkle_root"]==merkle(files))
    check("source withheld",man.get("engine_withheld") is True and not any(p.suffix==".py" and "verify" not in p.name for p in files))
    print(json.dumps({"checks":len(ck),"passed":sum(x["ok"] for x in ck),"failed":fail,"verdict":rep["verdict"]},indent=1))
    return 0 if not fail else 1
if __name__=="__main__": raise SystemExit(main())
