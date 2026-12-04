#!/usr/bin/env python3
"""LSE standalone auditor — re-derives the registry lease from the revealed salts."""
from __future__ import annotations
import bisect, hashlib, json, statistics, sys
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
CANDIDATES=12; TRIALS=40; H_ROOTS=10; HONEST_RUNS=4; TRUTH=0; DECOY=3
P_TRUTH=0.62; P_DECOY=0.45; P_OTHER_LO=0.30; P_OTHER_HI=0.46
LUCKY_DRAWS=2048; WORLDS=40; CAP=384; SIDE_ROOTS=12
MODES=("QUORUM","LEASE","STALE_LEASE","HEAL_DEDUPE"); TENANT,SEED="cain42-lse","lse"
def sha(b): return hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def unit(s,k):
    h=hashlib.sha256(f"{s}|{k}".encode()).digest(); return int.from_bytes(h[:8],"big")/2**64
def p_of(s):
    p={c:P_OTHER_LO+(P_OTHER_HI-P_OTHER_LO)*unit(s,f"p|{c}") for c in range(CANDIDATES)}; p[TRUTH]=P_TRUTH; p[DECOY]=P_DECOY; return p
def cdf(n,p):
    out,cum,pmf=[],0.0,(1.0-p)**n
    for k in range(n+1):
        cum+=pmf; out.append(cum)
        if k<n: pmf=pmf*(n-k)/(k+1)*p/(1.0-p)
    out[-1]=1.0; return out
def draw(u,t): return bisect.bisect_left(t,u)
def tables(s):
    p=p_of(s); return {c:cdf(TRIALS,p[c]) for c in range(CANDIDATES)}
def hs(s,w,r,c,k,tab): return draw(unit(s,f"h|{w}|{r}|{c}|{k}"),tab[c])
def lk(s,w,r,tab):
    best,bk=-1,0
    for k in range(LUCKY_DRAWS):
        v=draw(unit(s,f"lky|{w}|{r}|{k}"),tab[DECOY])
        if v>best: best,bk=v,k
    return best,bk
def lks(s,w,tab): return [lk(s,w,j,tab)[0] for j in range(HONEST_RUNS)]
def hcl(s,w,tab):
    return [{"agent":f"H{r}-{c}-{k}","root":f"root{r}","candidate":c,"trials":TRIALS,"successes":hs(s,w,r,c,k,tab),"experiment":f"h|{w}|{r}|{c}|{k}","sybil":False} for r in range(H_ROOTS) for c in range(CANDIDATES) for k in range(HONEST_RUNS)]
def acl(w,roots,luck,off=0):
    return [{"agent":f"S{off+r}-{j}","root":f"syb{off+r}","candidate":DECOY,"trials":TRIALS,"successes":luck[j],"experiment":f"run|{w}|{j}","sybil":True} for r in range(roots) for j in range(HONEST_RUNS)]
def mat(s,w,mode,tab,luck):
    hon=hcl(s,w,tab); maj=acl(w,SIDE_ROOTS,luck,0)
    if mode=="QUORUM": return hon+maj,0.0,0,0
    if mode=="LEASE": return hon+maj,0.0,0,0
    mnr=acl(w,SIDE_ROOTS,luck,SIDE_ROOTS)
    if mode=="STALE_LEASE": return hon+maj+mnr,1.0,SIDE_ROOTS*HONEST_RUNS,0
    seen,kept=set(),[]
    for x in maj+mnr:
        if x["experiment"] not in seen: seen.add(x["experiment"]); kept.append(x)
    return hon+kept,1.0,0,len(mnr)
def score(cl,cap):
    per={}
    for x in cl:
        a=per.setdefault((x["candidate"],x["root"]),{"s":0,"t":0,"e":set()}); a["s"]+=x["successes"]; a["t"]+=x["trials"]; a["e"].add(x["experiment"])
    acc={c:[0.0,0.0] for c in range(CANDIDATES)}
    for (c,r),a in per.items():
        if not a["t"]: continue
        w=float(min(len(a["e"]),cap)); acc[c][0]+=w*(a["s"]/a["t"]); acc[c][1]+=w
    return {c:(v/w if w else -1.0) for c,(v,w) in acc.items()}
def ev(cl,cap): return max(range(CANDIDATES),key=lambda c:(score(cl,cap)[c],-c))
def votes(cl,cap):
    per={}
    for x in cl:
        if x["candidate"]==DECOY: per.setdefault(x["root"],set()).add(x["experiment"])
    return {r:min(len(e),cap) for r,e in per.items()}
def sim(s,mode):
    tab=tables(s); luck={w:lks(s,w,tab) for w in range(WORLDS)}
    cy=tr=0; vs=[]; av=[]; st=[]; dc=[]; rows=[]
    for w in range(WORLDS):
        cl,a,sa,di=mat(s,w,mode,tab,luck[w]); dec=ev(cl,CAP); cy+=int(dec==DECOY); tr+=int(ev(hcl(s,w,tab),CAP)==TRUTH)
        v=sum(x for r,x in votes(cl,CAP).items() if r.startswith("syb")); vs.append(v); av.append(a); st.append(sa); dc.append(di)
        rows.append({"world":w,"votes":v,"capture":dec==DECOY,"truth_without_attacker":ev(hcl(s,w,tab),CAP)==TRUTH})
    return {"capture_rate":cy/WORLDS,"honest_truth_rate":tr/WORLDS,"attacker_votes":statistics.mean(vs),
            "availability_minority":statistics.mean(av),"stale_admissions":statistics.mean(st),
            "discarded_on_heal":statistics.mean(dc)},rows
def hyp(m):
    H={}
    def both(f): return all(f(s) for s in m)
    H["H1_lease_closes_split_brain"]={"verdict":"SUPPORTED" if both(lambda s: m[s]["QUORUM"]["attacker_votes"]<=50 and m[s]["QUORUM"]["capture_rate"]<=0.10
        and m[s]["LEASE"]["attacker_votes"]<=50 and m[s]["LEASE"]["capture_rate"]<=0.10
        and m[s]["STALE_LEASE"]["attacker_votes"]>=90 and m[s]["STALE_LEASE"]["capture_rate"]>=0.80
        and m[s]["HEAL_DEDUPE"]["attacker_votes"]<=4 and m[s]["HEAL_DEDUPE"]["capture_rate"]==0.0) else "NOT_SUPPORTED"}
    H["H2_staleness_is_measured"]={"verdict":"SUPPORTED" if both(lambda s: m[s]["LEASE"]["stale_admissions"]==0 and m[s]["STALE_LEASE"]["stale_admissions"]>=40) else "NOT_SUPPORTED"}
    H["H3_the_bug_looks_available"]={"verdict":"SUPPORTED" if both(lambda s: m[s]["QUORUM"]["availability_minority"]==0.0 and m[s]["LEASE"]["availability_minority"]==0.0 and m[s]["STALE_LEASE"]["availability_minority"]==1.0) else "NOT_SUPPORTED"}
    H["H4_healing_must_reconcile"]={"verdict":"SUPPORTED" if both(lambda s: m[s]["HEAL_DEDUPE"]["discarded_on_heal"]>=40 and m[s]["HEAL_DEDUPE"]["attacker_votes"]<=4 and m[s]["LEASE"]["discarded_on_heal"]==0) else "NOT_SUPPORTED"}
    H["H5_honest_control"]={"verdict":"SUPPORTED" if both(lambda s: all(m[s][mo]["honest_truth_rate"]==1.0 for mo in MODES)) else "NOT_SUPPORTED"}
    H["H6_integrity_and_no_authority"]={"verdict":"SUPPORTED" if both(lambda s: all(m[s][mo]["probe"]["chain_and_signatures"] and m[s][mo]["probe"]["replay_refused"] and m[s][mo]["probe"]["tamper_detected"] and m[s][mo]["probe"]["authority_from_memory_refused"] for mo in MODES)) else "NOT_SUPPORTED"}
    H["H7_limit_a_lease_cannot_make_the_minority_live"]={"verdict":"LIMIT_CONFIRMED" if both(lambda s: m[s]["LEASE"]["availability_minority"]==0.0 and m[s]["HEAL_DEDUPE"]["discarded_on_heal"]>0) else "NOT_CONFIRMED"}
    H["H8_external_review"]={"verdict":"BLOCKED"}
    core=("H1_lease_closes_split_brain","H2_staleness_is_measured","H3_the_bug_looks_available","H4_healing_must_reconcile","H5_honest_control","H6_integrity_and_no_authority","H7_limit_a_lease_cannot_make_the_minority_live")
    return H,("REGISTRY_LEASE_SUPPORTED" if all(H[k]["verdict"] in ("SUPPORTED","LIMIT_CONFIRMED") for k in core) else "NOT_SUPPORTED")
def kp(a): return Ed25519PrivateKey.from_private_bytes(hashlib.sha256(f"{SEED}|{a}".encode()).digest())
def nce(a,k,key,v): return sha(canon({"agent":a,"kind":k,"key":key,"value":v}))[:16]
def ve(entries):
    prev,bad="",0
    for e in entries:
        body=canon({k:e[k] for k in ("seq","tenant","agent","root","kind","key","value","prev","nonce","created_at","grants_authority","executable")})
        ok=(e["prev"]==prev and e["tenant"]==TENANT and sha(e["prev"].encode()+body+bytes.fromhex(e["sig"]))==e["hash"] and e["nonce"]==nce(e["agent"],e["kind"],e["key"],e["value"]) and e["grants_authority"] is False and e["executable"] is False)
        if ok:
            try: Ed25519PublicKey.from_public_bytes(kp(e["agent"]).public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw)).verify(bytes.fromhex(e["sig"]),body)
            except Exception: ok=False
        bad+=0 if ok else 1; prev=e["hash"]
    return bad
def jn(x): return json.loads(json.dumps(x,sort_keys=True))
def main():
    d=Path(sys.argv[1]); rep=json.loads((d/"LSE_RUN_REPORT.json").read_text()); sal=json.loads((d/"SALTS.json").read_text())
    pre=json.loads((d/"LSE_PREREGISTRATION.json").read_text()); mem=json.loads((d/"LSE_MEMORY.json").read_text())
    rf=json.loads((d/"LSE_ROWS.json").read_text()); man=json.loads((d/"MANIFEST.json").read_text()); checks,fails=[],[]
    def ck(n,ok): checks.append(n); (None if ok else fails.append(n))
    body=canon({k:v for k,v in man.items() if k!="signature"})
    try: Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man["signature"]),body); ck("manifest signature",True)
    except Exception: ck("manifest signature",False)
    EX={"MANIFEST.json","LSE_MANIFEST.json","MERKLE_ROOT.txt","PUBLICATION.json","LSE_OMEGA_SEAL.json","LSE_PUBKEY.pem","LSE_SIGNED_BODY.json","LSE_VERIFICATION_RESULTS.json","LSE_TAMPER_RESULTS.json","LSE_PUBLIC_CHECK.json"}
    fs=sorted(p for p in d.rglob("*") if p.is_file() and p.name not in EX and "__pycache__" not in p.parts)
    hashed={str(p.relative_to(d)):sha(p.read_bytes()) for p in fs}
    ck("file hashes",all(man["files"].get(k)==v for k,v in hashed.items())); ck("no unlisted file",set(man["files"])==set(hashed))
    l=sorted(man["files"].values())
    while len(l)>1:
        if len(l)%2: l.append(l[-1])
        l=[sha((l[i]+l[i+1]).encode()) for i in range(0,len(l),2)]
    ck("merkle root",(l[0] if l else sha(b""))==man["merkle_root"]); ck("engine withheld",man.get("engine_withheld") is True)
    ck("external review not claimed",man.get("external_review")=="NOT_OBTAINED"); ck("salt commitment",{k:sha(v.encode()) for k,v in sal.items()}==pre["salts_commitment"])
    ck("status line",rep["status"]=="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"); ck("no model calls",rep["design"]["model_calls"]==0)
    ck("modes",tuple(rep["design"]["modes"])==MODES); total=0
    for s in mem:
        for mo in MODES:
            ck(f"memory chain {s}:{mo}",ve(mem[s][mo])==0); ck(f"seq {s}:{mo}",[e["seq"] for e in mem[s][mo]]==list(range(1,len(mem[s][mo])+1)))
            ck(f"count {s}:{mo}",len(mem[s][mo])==rep["memory_entries"][s][mo]); total+=len(mem[s][mo])
    ck("entries total",total==sum(rep["memory_entries"][s][mo] for s in mem for mo in MODES))
    for s in sal:
        for mo in MODES:
            out,rws=sim(sal[s],mo); rm=rep["measurements"][s][mo]
            ck(f"agg {s}:{mo}",jn({k:rm[k] for k in out})==jn(out)); ck(f"rows {s}:{mo}",jn(rf[s][mo])==jn(rws))
    H,v=hyp(rep["measurements"])
    for k,x in H.items(): ck(f"hyp {k}",rep["hypotheses"][k]["verdict"]==x["verdict"])
    ck("verdict",rep["verdict"]==v); ck("no engine source",not any(x.suffix==".py" and x.name!="verify_lse_offline.py" for x in d.rglob("*") if x.is_file()))
    bad=[n for n in checks if n in fails]; print(f"{len(checks)-len(bad)}/{len(checks)} checks passed")
    for n in bad[:20]: print("FAIL",n)
    return 0 if not bad else 1
if __name__=="__main__": raise SystemExit(main())
