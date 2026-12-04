#!/usr/bin/env python3
"""PWR-1 standalone verifier: recomputes the decomposition, budget, hypotheses and verdict
from the shipped block statistics. Imports no CAIN code."""
from __future__ import annotations
import hashlib,json,math,sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
STATUS="AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL"; SESOI=0.05; Z=2.801585; V=(SESOI/Z)**2; CAPS=(12,24,48,96,500)
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(fs):
    l=sorted(sha(p.read_bytes()) for p in fs)
    while len(l)>1:
        if len(l)%2: l.append(l[-1])
        l=[sha((l[i]+l[i+1]).encode()) for i in range(0,len(l),2)]
    return l[0] if l else sha(b"")
def dec(c):
    n=c["n"]; bm=[float(x) for x in c["block_means"]]; bs=[int(x) for x in c["block_sizes"]]; K=len(bm)
    m=float(c["mean"]); ssw=float(c["ss_within"]); dfw=int(c["df_within"])
    sw2=ssw/dfw if dfw else 0.0
    ssb=sum(nk*(mk-m)**2 for nk,mk in zip(bs,bm))
    n0=(n-sum(nk*nk for nk in bs)/n)/(K-1) if K>1 else 1.0
    tau2=max(0.0,(ssb/(K-1)-sw2)/n0) if K>1 else 0.0
    nbar=n/K if K else 1.0; total=tau2+sw2/nbar
    return {"id":c["id"],"source":c["source"],"n":n,"blocks":K,"mean":m,"tau2":tau2,"sigma2":sw2,"nbar":nbar,
            "between_share":(tau2/total if total>0 else 0.0),"J_required":(max(1,math.ceil(total/V)) if total>0 else 1),
            "J_per_current_block":round((max(1,math.ceil(total/V)) if total>0 else 1)/max(K,1),3),"constant":total==0}
def rank(v):
    o=sorted(range(len(v)),key=lambda i:v[i]); r=[0]*len(v)
    for p,i in enumerate(o): r[i]=p
    return r
def rho(a,b):
    n=len(a)
    if n<3: return 0.0
    ra,rb=rank(a),rank(b); return 1-6*sum((x-y)**2 for x,y in zip(ra,rb))/(n*(n*n-1))
def main():
    root=Path(sys.argv[1] if len(sys.argv)>1 else ".").resolve(); ck,fail=[],[]
    def check(n,ok,d=""):
        ck.append({"check":n,"ok":bool(ok),"detail":str(d)[:200]})
        if not ok: fail.append(n)
    pre=json.loads((root/"PWR_PREREGISTRATION.json").read_text()); frz=json.loads((root/"PWR_ENGINE_FREEZE.json").read_text())
    rd=json.loads((root/"PWR_ROWS.json").read_text()); rep=json.loads((root/"PWR_RUN_REPORT.json").read_text()); man=json.loads((root/"MANIFEST.json").read_text())
    body={k:v for k,v in pre.items() if k!="prereg_sha256"}
    check("prereg hash",sha(canon(body))==pre["prereg_sha256"])
    check("freeze binds prereg",frz["prereg_sha256"]==pre["prereg_sha256"])
    check("report/rows bind prereg",rep["prereg_sha256"]==pre["prereg_sha256"]==rd["prereg_sha256"])
    check("report/rows bind engine",rep["engine_sha256"]==frz["files"]==rd["engine_sha256"]==pre["engine_files"])
    check("sealed",rep.get("sealed") is True and rd.get("sealed") is True)
    check("source bound",rd["design"]["source_sha256"]==rep["design"]["source_sha256"]==pre["design"]["source_sha256"])
    if fail:
        print(json.dumps({"checks":len(ck),"passed":sum(x["ok"] for x in ck),"failed":fail},indent=1)); return 1
    cells=[dec(c) for c in rd["raw"].values()]
    mism=[c["id"] for c in cells if c["id"] not in {r["id"]:r for r in rep["cells"]} or any(
        abs(c[k]-{r["id"]:r for r in rep["cells"]}[c["id"]][k])>1e-9 for k in ("tau2","sigma2","nbar","between_share","J_required"))]
    check("every cell recomputes",not mism,mism[:4])
    Js=[c["J_required"] for c in cells]; summ={"contrasts":len(cells),"median_J":sorted(Js)[len(Js)//2],"max_J":max(Js),
        "buckets":{f"at_most_{cap}":sum(1 for j in Js if j<=cap) for cap in CAPS}}
    check("summary recomputes",all(summ[k]==rep["summary"][k] for k in summ))
    prs=[c for c in cells if c["source"] in ("PRS-1","META-1")]; cmpx=[c for c in cells if c["source"] in ("CMP-1","XGR-1")]
    hy={}
    hy["H1_median_block_budget_at_least_48"]=summ["median_J"]>=48
    hy["H2_prs_and_meta_mostly_reachable"]=sum(1 for c in prs if c["J_required"]<=48)/len(prs)>=0.70
    hy["H3_cmp_and_xgr_not_reachable_at_96"]=sum(1 for c in cmpx if c["J_required"]<=96)/len(cmpx)<=0.25
    hy["H4_between_block_variance_dominates_cmp_xgr"]=sum(1 for c in cmpx if c["between_share"]>=0.5)>=8
    hy["H5_between_share_predicts_the_budget"]=rho([c["between_share"] for c in cells],[math.log(max(c["J_required"],1)) for c in cells])>=0.80
    pairs={}
    for c in cells:
        if c["source"]=="PRS-1":
            p=c["id"].split("/"); pairs.setdefault("/".join(p[:2]),{})[p[-1]]=c["J_required"]
    both=[v for v in pairs.values() if len(v)==2]
    hy["H6_prs_budget_stable_across_salts"]=(rho([v[sorted(v)[0]] for v in both],[v[sorted(v)[1]] for v in both]) if len(both)>=3 else 0.0)>=0.60
    for k,v in hy.items(): check(k,rep["hypotheses"][k]["supported"]==bool(v),v)
    vs="BLOCK_BUDGET_MAPPED" if all(hy.values()) else "NOT_SUPPORTED"
    check("verdict",rep["verdict"]==vs==rd["verdict"])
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
