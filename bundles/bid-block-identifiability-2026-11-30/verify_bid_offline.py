#!/usr/bin/env python3
"""BID-1 standalone verifier: recomputes the classification, budget, hypotheses and verdict
from the shipped block statistics. Imports no CAIN code."""
from __future__ import annotations
import hashlib,json,math,sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
STATUS="AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL"; SESOI=0.05; Z=2.801585; V=(SESOI/Z)**2
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(fs):
    l=sorted(sha(p.read_bytes()) for p in fs)
    while len(l)>1:
        if len(l)%2: l.append(l[-1])
        l=[sha((l[i]+l[i+1]).encode()) for i in range(0,len(l),2)]
    return l[0] if l else sha(b"")
def cls(c):
    n=c["n"]; bs=[int(x) for x in c["block_sizes"]]; bm=[float(x) for x in c["block_means"]]; K=len(bs); dfw=int(c["df_within"]); m=float(c["mean"])
    ssb=sum(nk*(mk-m)**2 for nk,mk in zip(bs,bm)); identifiable=dfw>=1
    o={"id":c["id"],"source":c["source"],"n":n,"blocks":K,"pairs_per_block":round(n/K,4),"df_within":dfw,
       "identifiable":identifiable,"mean":m,"tau2":None,"sigma2":None,"nbar":None,"between_share":None,"J_required":None,"sd":None,"plain_n_required":None}
    if identifiable:
        sw2=float(c["ss_within"])/dfw; nbar=n/K
        n0=(n-sum(x*x for x in bs)/n)/(K-1) if K>1 else 1.0
        tau2=max(0.0,(ssb/(K-1)-sw2)/n0) if K>1 else 0.0; total=tau2+sw2/nbar
        o.update({"tau2":tau2,"sigma2":sw2,"nbar":nbar,"between_share":(tau2/total if total>0 else 0.0),
                  "J_required":(max(1,math.ceil(total/V)) if total>0 else 1)})
    else:
        sd=math.sqrt(ssb/(n-1)) if n>1 else 0.0
        o.update({"sd":sd,"plain_n_required":max(1,math.ceil((Z*sd/SESOI)**2)) if sd>0 else 1})
    return o
def main():
    root=Path(sys.argv[1] if len(sys.argv)>1 else ".").resolve(); ck,fail=[],[]
    def check(n,ok,d=""):
        ck.append({"check":n,"ok":bool(ok),"detail":str(d)[:200]})
        if not ok: fail.append(n)
    pre=json.loads((root/"BID_PREREGISTRATION.json").read_text()); frz=json.loads((root/"BID_ENGINE_FREEZE.json").read_text())
    rd=json.loads((root/"BID_ROWS.json").read_text()); rep=json.loads((root/"BID_RUN_REPORT.json").read_text()); man=json.loads((root/"MANIFEST.json").read_text())
    body={k:v for k,v in pre.items() if k!="prereg_sha256"}
    check("prereg hash",sha(canon(body))==pre["prereg_sha256"])
    check("freeze binds prereg",frz["prereg_sha256"]==pre["prereg_sha256"])
    check("report/rows bind prereg",rep["prereg_sha256"]==pre["prereg_sha256"]==rd["prereg_sha256"])
    check("report/rows bind engine",rep["engine_sha256"]==frz["files"]==rd["engine_sha256"]==pre["engine_files"])
    check("sealed",rep.get("sealed") is True and rd.get("sealed") is True)
    check("source bound",rd["design"]["source_sha256"]==rep["design"]["source_sha256"]==pre["design"]["source_sha256"])
    if fail:
        print(json.dumps({"checks":len(ck),"passed":sum(x["ok"] for x in ck),"failed":fail},indent=1)); return 1
    cells=[cls(c) for c in rd["raw"].values()]
    byid={r["id"]:r for r in rep["cells"]}
    mism=[]
    for c in cells:
        r=byid.get(c["id"])
        if r is None: mism.append(c["id"]); continue
        if any(c[k]!=r[k] for k in ("identifiable","df_within","blocks","pairs_per_block")):
            mism.append(c["id"]); continue
        for k in ("tau2","sigma2","nbar","between_share","J_required","sd","plain_n_required"):
            if c[k] is None or r[k] is None:
                if c[k]!=r[k]: mism.append(c["id"]); break
            elif abs(c[k]-r[k])>1e-9: mism.append(c["id"]); break
    check("every cell recomputes",not mism,mism[:4])
    ident=[c for c in cells if c["identifiable"]]; non=[c for c in cells if not c["identifiable"]]
    js=sorted(c["J_required"] for c in ident); ns=sorted(c["plain_n_required"] for c in non)
    s={"contrasts":len(cells),"identifiable":len(ident),"non_identifiable":len(non),
       "identifiable_median_J":js[len(js)//2],"identifiable_at_most_48":sum(1 for j in js if j<=48),
       "non_identifiable_median_plain_n":ns[len(ns)//2],"non_identifiable_over_500":sum(1 for x in ns if x>500)}
    check("summary recomputes",all(s[k]==rep["summary"][k] for k in s))
    hy={}
    hy["H1_cmp_xgr_are_singleton_blocks"]=(len(non)==24 and all(c["df_within"]==0 for c in non) and all(c["source"] in ("CMP-1","XGR-1") for c in non))
    hy["H2_prs_meta_repeat_blocks"]=(len(ident)==26 and all(c["df_within"]>=1 for c in ident) and all(c["source"] in ("PRS-1","META-1") for c in ident))
    hy["H3_identifiable_median_at_most_48"]=s["identifiable_median_J"]<=48
    hy["H4_identifiable_mostly_reachable"]=s["identifiable_at_most_48"]/len(ident)>=0.70
    hy["H5_singleton_contrasts_need_more_than_500"]=s["non_identifiable_over_500"]>=10
    hy["H6_pwr1_mixed_median_was_inflated"]=79>s["identifiable_median_J"]
    for k,v in hy.items(): check(k,rep["hypotheses"][k]["supported"]==bool(v),v)
    vs="BLOCK_IDENTIFIABILITY_CORRECTED" if all(hy.values()) else "NOT_SUPPORTED"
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
