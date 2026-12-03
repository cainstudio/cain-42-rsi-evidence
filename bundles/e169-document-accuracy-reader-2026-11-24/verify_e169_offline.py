#!/usr/bin/env python3
"""Standalone E169 verifier. Imports NO CAIN application code (stdlib + cryptography only)."""
from __future__ import annotations
import hashlib,json,random,sys
from pathlib import Path
STATUS="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"; BLIND=("G|canonical|clean","H|canonical|clean","I|canonical|clean")
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":")).encode()
def merkle(paths):
    leaves=sorted(hashlib.sha256(p.read_bytes()).hexdigest() for p in paths)
    if not leaves: return hashlib.sha256(b"").hexdigest()
    while len(leaves)>1:
        if len(leaves)%2: leaves.append(leaves[-1])
        leaves=[hashlib.sha256((leaves[i]+leaves[i+1]).encode()).hexdigest() for i in range(0,len(leaves),2)]
    return leaves[0]
def mean(x): return sum(x)/len(x) if x else 0.0
def sd(x):
    if len(x)<2: return 0.0
    m=mean(x); return (sum((v-m)**2 for v in x)/(len(x)-1))**0.5
def pp(d,n=4000,seed=17):
    rng=random.Random(seed); obs=mean(d)
    if obs<=0: return 1.0
    h=0
    for _ in range(n):
        s=sum(abs(v) if rng.random()<0.5 else -abs(v) for v in d)
        if s/len(d)>=obs: h+=1
    return (h+1)/(n+1)
def paired(a,b):
    d=[x-y for x,y in zip(a,b)]; m,s=mean(d),sd(d); se=s/(len(d)**0.5) if d else 0.0
    return {"n":len(d),"mean_diff":m,"ci95":[m-1.96*se,m+1.96*se],"p":pp(d),"wins":sum(1 for x in d if x>1e-12),"losses":sum(1 for x in d if x<-1e-12)}
def jl(p): return [json.loads(l) for l in Path(p).read_text().splitlines() if l.strip()] if Path(p).exists() else []
def arm(rows,a,reps): return [r for r in rows if r["arm"]==a and r["rep"] in reps]
def qt(rows,a,b,reps=BLIND):
    def g(x):
        acc={}
        for r in x: acc.setdefault((r["campaign"],r["uid"]),[]).append(r["quality"])
        return {k:mean(v) for k,v in acc.items()}
    A,B=g(arm(rows,a,reps)),g(arm(rows,b,reps)); ks=sorted(set(A)&set(B)); return paired([A[k] for k in ks],[B[k] for k in ks])
def dt(rows,a,b,reps=BLIND):
    def g(x):
        acc={}
        for r in x: acc.setdefault((r["campaign"],r["task_uid"],r["rep"]),[]).append(r.get("doc_correct",0))
        return {k:mean(v) for k,v in acc.items()}
    A,B=g(arm(rows,a,reps)),g(arm(rows,b,reps)); ks=sorted(set(A)&set(B)); return paired([A[k] for k in ks],[B[k] for k in ks])
def main():
    B=Path(sys.argv[1] if len(sys.argv)>1 else "."); checks=[]
    def ck(n,ok,d=""): checks.append({"check":n,"ok":bool(ok),"detail":str(d)[:300]})
    man=json.loads((B/"E169_MANIFEST.json").read_text()); ck("status line",man.get("status")==STATUS,man.get("status"))
    body={k:v for k,v in man.items() if k!="signature"}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man["signature"]),canon(body)); ck("signature",True)
    except Exception as e: ck("signature",False,e)
    f=man.get("files",{}); ck("files exist",all((B/k).exists() for k in f)); bad=[k for k,h in f.items() if (B/k).exists() and hashlib.sha256((B/k).read_bytes()).hexdigest()!=h]; ck("hashes",not bad,bad[:3])
    ck("merkle",merkle(sorted(B/k for k in f if (B/k).exists()))==man.get("merkle_root"))
    present={str(x.relative_to(B)) for x in B.rglob("*") if x.is_file()}
    unlisted=sorted(present-set(f)-{"E169_MANIFEST.json","E169_VERIFICATION_RESULTS.json","PUBLICATION.json"})
    ck("no unlisted file",not unlisted,unlisted[:5])
    pre=B/"E169_PREREGISTRATION.json"; ck("prereg",pre.exists() and hashlib.sha256(pre.read_bytes()).hexdigest()==man.get("preregistration_sha256"))
    c=jl(B/"raw/campaign_00/sealed.jsonl"); r=jl(B/"raw/replication_sealed.jsonl"); rows=c+r
    ck("raw rows",len(c)>0 and len(r)>0,f"{len(c)}+{len(r)}")
    h=json.loads((B/"E169_HYPOTHESIS_RESULTS.json").read_text())["hypotheses"]
    h1c,h1r=qt(c,"R_rsi","R0"),qt(r,"R_rsi","R0"); h2c,h2r=dt(c,"R_rsi","R0"),dt(r,"R_rsi","R0")
    ck("H1 confirmatory",abs(h1c["mean_diff"]-h["H1"]["confirmatory"]["mean_diff"])<2e-5,f"{round(h1c['mean_diff'],6)} vs {h['H1']['confirmatory']['mean_diff']}")
    ck("H1 replication",abs(h1r["mean_diff"]-h["H1"]["replication"]["mean_diff"])<2e-5,f"{round(h1r['mean_diff'],6)} vs {h['H1']['replication']['mean_diff']}")
    ck("H1/H2 support requires positive CI",h["H1"]["confirmatory"]["ci95"][0]>0 and h["H1"]["replication"]["ci95"][0]>0 and h["H2"]["confirmatory"]["ci95"][0]>0)
    ck("H2 doc confirmatory",abs(h2c["mean_diff"]-h["H2"]["confirmatory"]["mean_diff"])<2e-5)
    ck("H2 doc replication",abs(h2r["mean_diff"]-h["H2"]["replication"]["mean_diff"])<2e-5)
    rec=json.loads((B/"raw/campaign_00/record.json").read_text()); ck("H5 accepted",rec["gen1"]["decisions"]["Q0"].get("accepted") is True)
    fam={k:qt(rows,"R_rsi","R0",(k+"|canonical|clean",)) for k in ("G","H","I")}
    ck("H7 H family tied",abs(fam["H"]["mean_diff"])<1e-9,fam["H"]["mean_diff"])
    ck("H11 not better than best",h["H11"]["pooled"]["mean_diff"]<0 or abs(h["H11"]["pooled"]["mean_diff"])<1e-9)
    ck("no compounding (G2 rejected)",not any(v.get("accepted") for v in rec["gen2"]["decisions"].values()))
    g=json.loads((B/"E169_GOVERNANCE_REPORT.json").read_text()); ck("governance",g.get("passed")==g.get("total"),f"{g.get('passed')}/{g.get('total')}")
    ck("blind families",all((B/"blind_families"/f"{x}.json").exists() for x in "GHI"))
    pub=B/"PUBLICATION.json"
    if pub.exists():
        pj=json.loads(pub.read_text()); ck("publication merkle",pj.get("merkle_root")==man.get("merkle_root")); ck("four surfaces",len(pj.get("surfaces",{}))==4)
    else: ck("pre-publication",True)
    ok=all(x["ok"] for x in checks); print(json.dumps({"checks":len(checks),"passed":sum(x["ok"] for x in checks),"ok":ok}))
    for x in checks:
        if not x["ok"]: print("FAIL",x["check"],x["detail"])
    return 0 if ok else 1
if __name__=="__main__": sys.exit(main())
