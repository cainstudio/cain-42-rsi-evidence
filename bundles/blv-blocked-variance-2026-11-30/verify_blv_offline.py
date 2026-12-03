#!/usr/bin/env python3
"""BLV-1 standalone verifier: re-simulates Part A from the salts, recomputes Part B from the
shipped block statistics, and checks every hypothesis and the verdict. No CAIN imports."""
from __future__ import annotations
import hashlib,json,math,random,sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
STATUS="AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL"
MU_HI=0.08; TAU=0.25; SIGMA=0.30; J=12; N_J=3; Z_MDE=2.801585; Z_CI=1.959964; T_ROBUST=2.200985
SESOI=0.05; REPS=2000; ARMS=("plain","fixed","robust","random","shop"); SHOP_K=20
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(fs):
    l=sorted(sha(p.read_bytes()) for p in fs)
    while len(l)>1:
        if len(l)%2: l.append(l[-1])
        l=[sha((l[i]+l[i+1]).encode()) for i in range(0,len(l),2)]
    return l[0] if l else sha(b"")
def sim(salt,mu,rep):
    rng=random.Random(int.from_bytes(hashlib.sha256(f"{salt}|{mu}|{rep}".encode()).digest()[:8],"big"))
    out=[]
    for _ in range(J):
        b=rng.gauss(0,TAU)
        out.append([mu+b+rng.gauss(0,SIGMA) for _ in range(N_J)])
    return out
def flat(b): return [v for g in b for v in g]
def mv(groups,mode):
    n=sum(len(g) for g in groups); m=sum(sum(g) for g in groups)/n
    if mode=="plain":
        d=flat(groups); sd=math.sqrt(sum((v-m)**2 for v in d)/(n-1)) if n>1 else 0.0
        return m,(sd/math.sqrt(n) if n>1 else 0.0)
    if mode=="robust":
        K=len(groups)
        if K<2: return m,mv(groups,"plain")[1]
        var=sum(((len(g)/n)**2)*((sum(g)/len(g)-m)**2) for g in groups)
        return m,math.sqrt(var*K/(K-1))
    ss=0.0; df=0
    for g in groups:
        if len(g)>1:
            mk=sum(g)/len(g); ss+=sum((v-mk)**2 for v in g); df+=len(g)-1
    if df==0: return m,mv(groups,"plain")[1]
    sp2=ss/df; return m,math.sqrt(sum(((len(g)/n)**2)*(sp2/len(g)) for g in groups))
def shuffled(b,seed,sizes):
    vals=flat(b); random.Random(seed).shuffle(vals); out=[]; i=0
    for k in sizes: out.append(vals[i:i+k]); i+=k
    return [g for g in out if g]
def arms(b,rep):
    sizes=[len(x) for x in b]; rand=shuffled(b,9000019+rep,sizes)
    shop=min((mv(shuffled(b,5000+rep*7+k,sizes),"fixed") for k in range(SHOP_K)),key=lambda t:t[1])
    return {"plain":mv([flat(b)],"plain"),"fixed":mv(b,"fixed"),"robust":mv(b,"robust"),"random":mv(rand,"fixed"),"shop":shop}
def run_salt(salt):
    rows=[]
    for mu,tag in ((0.0,"null"),(MU_HI,"alt")):
        for rep in range(REPS):
            a=arms(sim(salt,mu,rep),rep)
            for arm in ARMS:
                m,se=a[arm]; crit=T_ROBUST if arm=="robust" else Z_CI
                rows.append((arm,tag,m,se,int(abs(m-mu)<=crit*se),int(abs(m)>crit*se)))
    cells={}
    for arm in ARMS:
        for tag in ("null","alt"):
            rs=[r for r in rows if r[0]==arm and r[1]==tag]; est=[r[2] for r in rs]; m=sum(est)/len(est)
            cells[f"{arm}|{tag}"]={"reps":len(rs),"mean_est":round(m,9),
                "bias":round(m-(MU_HI if tag=="alt" else 0.0),9),
                "coverage":round(sum(r[4] for r in rs)/len(rs),6),
                "reject_rate":round(sum(r[5] for r in rs)/len(rs),6),
                "mean_se":round(sum(r[3] for r in rs)/len(rs),9),
                "empirical_sd":round(math.sqrt(sum((x-m)**2 for x in est)/(len(est)-1)),9)}
    return cells
def verdict(m,se):
    mde=Z_MDE*se
    if mde>=SESOI: return "UNDERPOWERED"
    if m>=SESOI and m>=mde: return "CONFIRMED"
    if m<=-SESOI and abs(m)>=mde: return "NEGATIVE"
    return "INFORMATIVE_NULL"
def main():
    root=Path(sys.argv[1] if len(sys.argv)>1 else ".").resolve(); ck,fail=[],[]
    def check(n,ok,d=""):
        ck.append({"check":n,"ok":bool(ok),"detail":str(d)[:240]})
        if not ok: fail.append(n)
    pre=json.loads((root/"BLV_PREREGISTRATION.json").read_text()); frz=json.loads((root/"BLV_ENGINE_FREEZE.json").read_text())
    rd=json.loads((root/"BLV_ROWS.json").read_text()); rep=json.loads((root/"BLV_RUN_REPORT.json").read_text())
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
    sc={s:run_salt(s) for s in salts}
    mism=[s for s in salts if json.dumps(sc[s],sort_keys=True,default=float)!=json.dumps(rd["part_a"][s]["cells"],sort_keys=True,default=float)]
    check("every simulated cell recomputes",not mism,mism)
    rm=[s2 for s2 in salts if json.dumps(sc[s2],sort_keys=True,default=float)!=json.dumps(rep["part_a"][s2]["cells"],sort_keys=True,default=float)]
    check("report part A matches the recomputation",not rm,rm)
    # Part B
    pb={}
    for k,c in rd["part_b"].items():
        n=c["n"]; bm=c["block_means"]; bs=c["block_sizes"]; K=len(bm)
        m=sum(nk*mk for nk,mk in zip(bs,bm))/n
        se_r=math.sqrt(sum(((nk/n)**2)*((mk-m)**2) for nk,mk in zip(bs,bm))*K/(K-1)) if K>1 else c["se_plain"]
        sp2=c["ss_within"]/c["df_within"] if c["df_within"] else c["se_plain"]**2*n
        se_f=math.sqrt(sum(((nk/n)**2)*(sp2/nk) for nk in bs))
        pb[k]={"id":k,"source":c["source"],"n":n,"blocks":K,"mean":m,
               "se_plain":c["se_plain"],"se_fixed":se_f,"se_robust":se_r,
               "mde_plain":Z_MDE*c["se_plain"],"mde_fixed":Z_MDE*se_f,"mde_robust":Z_MDE*se_r,
               "verdict_plain":verdict(m,c["se_plain"]),"verdict_fixed":verdict(m,se_f),"verdict_robust":verdict(m,se_r)}
    bm2=[k for k in pb if any(abs(pb[k][f]-rd["part_b"][k][f])>1e-9 for f in ("mean","se_fixed","se_robust","mde_fixed","mde_robust")) or pb[k]["verdict_robust"]!=rd["part_b"][k]["verdict_robust"]]
    check("every docket contrast recomputes",not bm2,bm2[:4])
    vals=list(pb.values()); dec_p=sum(1 for r in vals if r["mde_plain"]<=SESOI); dec_f=sum(1 for r in vals if r["mde_fixed"]<=SESOI); dec_r=sum(1 for r in vals if r["mde_robust"]<=SESOI)
    flip_r=[r for r in vals if r["verdict_plain"]!=r["verdict_robust"]]; flip_f=[r for r in vals if r["verdict_plain"]!=r["verdict_fixed"]]
    c=sc[salts[0]]; c2=sc[salts[1]]
    A=lambda cc,k: cc[f"{k}|null"]; B=lambda cc,k: cc[f"{k}|alt"]
    cal=lambda cc: cc["robust|null"]["reject_rate"]<=0.07 and cc["robust|null"]["coverage"]>=0.93
    hy={}
    hy["A1_unbiased"]=all(abs(B(c,k)["bias"])<=0.01 for k in ("plain","fixed","robust"))
    hy["A2_plain_ignores_clustering"]=A(c,"plain")["reject_rate"]>0.10
    hy["A3_fixed_block_variance_too_small"]=A(c,"fixed")["reject_rate"]>0.10
    hy["A4_robust_calibrated"]=cal(c)
    hy["A5_robust_is_the_only_calibrated_arm"]=cal(c) and all(not (A(c,k)["coverage"]>=0.93 and A(c,k)["reject_rate"]<=0.07) for k in ("plain","fixed","random","shop"))
    hy["A6_replicated_on_salt2"]=all(abs(B(c2,k)["bias"])<=0.01 for k in ("plain","fixed","robust")) and A(c2,"plain")["reject_rate"]>0.10 and A(c2,"fixed")["reject_rate"]>0.10 and cal(c2)
    hy["B1_robust_is_less_decidable_than_fixed"]=dec_r<dec_f
    hy["B2_robust_resolves_at_most_two"]=len(flip_r)<=2
    hy["B3_robust_makes_no_new_positive"]=all(r["verdict_robust"]!="CONFIRMED" for r in flip_r)
    for k,v in hy.items(): check(k,rep["hypotheses"][k]["supported"]==bool(v),v)
    vs="BLOCKED_VARIANCE_CORRECTED" if all(hy.values()) else "NOT_SUPPORTED"
    check("verdict",rep["verdict"]==vs==rd["verdict"])
    check("counts",rep["hypotheses_supported"]==sum(hy.values()) and rep["hypotheses_total"]==len(hy))
    check("summary counts",rep["summary"]["decidable_plain"]==dec_p and rep["summary"]["decidable_fixed"]==dec_f
          and rep["summary"]["decidable_robust"]==dec_r and rep["summary"]["flips_fixed"]==len(flip_f)
          and rep["summary"]["flips_robust"]==len(flip_r))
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
