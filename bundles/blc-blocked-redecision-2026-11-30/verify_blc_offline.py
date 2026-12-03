#!/usr/bin/env python3
"""BLC-1 standalone verifier: recomputes every contrast, placebo draw, hypothesis and the
verdict from the shipped pairs and salts. Imports no CAIN code."""
from __future__ import annotations
import hashlib,json,math,random,statistics,sys
from collections import defaultdict
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
STATUS="AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL"; SESOI=0.05; Z=2.801585; DRAWS=200
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(fs):
    l=sorted(sha(p.read_bytes()) for p in fs)
    while len(l)>1:
        if len(l)%2: l.append(l[-1])
        l=[sha((l[i]+l[i+1]).encode()) for i in range(0,len(l),2)]
    return l[0] if l else sha(b"")
def key(pid): return pid.split(":",1)[0] if ":" in pid else pid
def groups(ps):
    g=defaultdict(list)
    for pid,a,b in ps: g[key(pid)].append(float(b)-float(a))
    return dict(g)
def plain(ps):
    x=[float(b)-float(a) for _,a,b in ps]; n=len(x); m=sum(x)/n
    sd=math.sqrt(sum((v-m)**2 for v in x)/(n-1)) if n>1 else 0.0
    return n,m,(sd/math.sqrt(n) if n>1 else 0.0)
def blocked(ps):
    g=groups(ps); n=len(ps); m=sum(float(b)-float(a) for _,a,b in ps)/n; ss=0.0; df=0
    for xs in g.values():
        if len(xs)>1:
            mk=sum(xs)/len(xs); ss+=sum((v-mk)**2 for v in xs); df+=len(xs)-1
    if df==0 or len(g)==n: return n,m,plain(ps)[2],df,len(g)
    sp2=ss/df; return n,m,math.sqrt(sum(((len(xs)/n)**2)*(sp2/len(xs)) for xs in g.values())),df,len(g)
def placebo(ps,seed):
    g=groups(ps); sizes=[len(xs) for xs in g.values()]; vals=[v for xs in g.values() for v in xs]
    random.Random(seed).shuffle(vals); n=len(vals); ss=0.0; df=0; i=0
    for k in sizes:
        seg=vals[i:i+k]; i+=k
        if k>1:
            mk=sum(seg)/k; ss+=sum((v-mk)**2 for v in seg); df+=k-1
    if df==0: return plain(ps)[2]
    sp2=ss/df; return math.sqrt(sum(((k/n)**2)*(sp2/k) for k in sizes))
def verdict(m,se):
    mde=Z*se
    if mde>=SESOI: return "UNDERPOWERED"
    if m>=SESOI and m>=mde: return "CONFIRMED"
    if m<=-SESOI and abs(m)>=mde: return "NEGATIVE"
    return "INFORMATIVE_NULL"
def main():
    root=Path(sys.argv[1] if len(sys.argv)>1 else ".").resolve(); ck,fail=[],[]
    def check(n,ok,d=""):
        ck.append({"check":n,"ok":bool(ok),"detail":str(d)[:240]})
        if not ok: fail.append(n)
    pre=json.loads((root/"BLC_PREREGISTRATION.json").read_text()); frz=json.loads((root/"BLC_ENGINE_FREEZE.json").read_text())
    rd=json.loads((root/"BLC_ROWS.json").read_text()); rep=json.loads((root/"BLC_RUN_REPORT.json").read_text())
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
    for pid,ps in rd["pairs"].items():
        n,m,sep=plain(ps); n2,m2,seb,df,nb=blocked(ps)
        r={"id":pid,"source":pid.split("/")[0],"n":n,"mean_plain":m,"se_plain":sep,"mde_plain":Z*sep,
           "mean_blocked":m2,"se_blocked":seb,"mde_blocked":Z*seb,"df_blocked":df,"blocks":nb,
           "verdict_plain":verdict(m,sep),"verdict_blocked":verdict(m2,seb)}
        for salt in salts:
            base=int.from_bytes(hashlib.sha256(salt.encode()).digest()[:8],"big")
            r[f"se_placebo|{salt}"]=statistics.median(placebo(ps,base+i) for i in range(DRAWS))
        cells[pid]=r
    mism=[]
    for k,v in cells.items():
        rv=rep["cells"].get(k)
        if rv is None or json.dumps(v,sort_keys=True,default=float)!=json.dumps(rv,sort_keys=True,default=float): mism.append(k)
    check("every contrast recomputes",not mism,mism[:4])
    vals=list(cells.values()); dec_p=sum(1 for r in vals if r["mde_plain"]<=SESOI); dec_b=sum(1 for r in vals if r["mde_blocked"]<=SESOI)
    flips=[r for r in vals if r["verdict_plain"]!=r["verdict_blocked"]]; sources=sorted({r["source"] for r in vals})
    med=lambda xs: statistics.median(xs) if xs else 1.0
    ratio={s:med([r["se_blocked"]/r["se_plain"] for r in vals if r["source"]==s and r["se_plain"]>0]) for s in sources}
    pra={s:med([r[f"se_placebo|{salts[0]}"]/r["se_plain"] for r in vals if r["source"]==s and r["se_plain"]>0]) for s in sources}
    best=min(ratio,key=ratio.get)
    hy={}
    hy["H1_point_estimate_unchanged"]=all(abs(r["mean_plain"]-r["mean_blocked"])<=1e-12 for r in vals)
    hy["H2_more_contrasts_become_decidable"]=dec_b-dec_p>=5
    hy["H3_no_verdict_flips_to_confirmed"]=all(r["verdict_blocked"]!="CONFIRMED" for r in flips)
    hy["H4_blocking_reduces_se_in_a_source_and_never_hurts"]=ratio[best]<=0.50 and all(v<=1.05 for v in ratio.values())
    hy["H5_random_reblock_does_not_explain_it"]=pra[best]>=0.90
    hy["H6_replicated_under_salt2"]=(dec_b-dec_p>=5 and all(r["verdict_blocked"]!="CONFIRMED" for r in flips)
        and med([r[f"se_placebo|{salts[1]}"]/r["se_plain"] for r in vals if r["source"]==best and r["se_plain"]>0])>=0.90)
    for k,v in hy.items(): check(k,rep["hypotheses"][k]["supported"]==bool(v),v)
    verdict_s="BLOCKED_REDECISION_SUPPORTED" if all(hy.values()) else "NOT_SUPPORTED"
    check("verdict",rep["verdict"]==verdict_s==rd["verdict"])
    check("counts",rep["hypotheses_supported"]==sum(hy.values()) and rep["hypotheses_total"]==len(hy))
    check("summary counts",rep["summary"]["decidable_plain"]==dec_p and rep["summary"]["decidable_blocked"]==dec_b
          and rep["summary"]["flips"]==len(flips) and rep["summary"]["flips_to_confirmed"]==0)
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
