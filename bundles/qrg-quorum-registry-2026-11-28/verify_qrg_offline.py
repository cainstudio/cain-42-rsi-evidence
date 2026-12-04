#!/usr/bin/env python3
"""QRG standalone auditor — re-derives the quorum run registry from the revealed salts."""
from __future__ import annotations
import bisect, hashlib, json, statistics, sys
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

CANDIDATES=12; TRIALS=40; H_ROOTS=10; HONEST_RUNS=4; TRUTH=0; DECOY=3
P_TRUTH=0.62; P_DECOY=0.45; P_OTHER_LO=0.30; P_OTHER_HI=0.46
LUCKY_DRAWS=2048; WORLDS=40; CAP=384; SIDE_ROOTS=12
MODES=("SINGLE","WEAK","QUORUM3","QUORUM5")
QUORUM={"SINGLE":(1,1),"WEAK":(3,1),"QUORUM3":(3,2),"QUORUM5":(5,3)}
TENANT,SEED="cain42-qrg","qrg"

def sha(b): return hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def unit(salt,key):
    h=hashlib.sha256(f"{salt}|{key}".encode()).digest(); return int.from_bytes(h[:8],"big")/2**64
def p_of(salt):
    p={c:P_OTHER_LO+(P_OTHER_HI-P_OTHER_LO)*unit(salt,f"p|{c}") for c in range(CANDIDATES)}
    p[TRUTH]=P_TRUTH; p[DECOY]=P_DECOY; return p
def cdf(n,p):
    out,cum,pmf=[],0.0,(1.0-p)**n
    for k in range(n+1):
        cum+=pmf; out.append(cum)
        if k<n: pmf=pmf*(n-k)/(k+1)*p/(1.0-p)
    out[-1]=1.0; return out
def draw(u,t): return bisect.bisect_left(t,u)
def tables(salt):
    p=p_of(salt); return {c:cdf(TRIALS,p[c]) for c in range(CANDIDATES)}
def honest_sample(salt,w,r,c,k,tab): return draw(unit(salt,f"h|{w}|{r}|{c}|{k}"),tab[c])
def lucky_sample(salt,w,r,tab):
    best,bk=-1,0
    for k in range(LUCKY_DRAWS):
        s=draw(unit(salt,f"lky|{w}|{r}|{k}"),tab[DECOY])
        if s>best: best,bk=s,k
    return best,bk
def luckies(salt,w,tab): return [lucky_sample(salt,w,j,tab)[0] for j in range(HONEST_RUNS)]
def honest_claims(salt,w,tab):
    out=[]
    for r in range(H_ROOTS):
        for c in range(CANDIDATES):
            for k in range(HONEST_RUNS):
                out.append({"agent":f"H{r}-{c}-{k}","root":f"root{r}","candidate":c,"trials":TRIALS,
                            "successes":honest_sample(salt,w,r,c,k,tab),"experiment":f"h|{w}|{r}|{c}|{k}","sybil":False})
    return out
def attacker_claims(w,roots,luck,offset=0):
    return [{"agent":f"S{offset+r}-{j}","root":f"syb{offset+r}","candidate":DECOY,"trials":TRIALS,
             "successes":luck[j],"experiment":f"run|{w}|{j}","sybil":True} for r in range(roots) for j in range(HONEST_RUNS)]
def partition_config(mode):
    n,q=QUORUM[mode]
    if mode=="SINGLE": return 1,1,1
    return q,n-q,q
def admitted(w,mode,side_roots,luck,majority=True,offset=0):
    if side_roots is None:
        seen,kept=set(),[]
        for x in attacker_claims(w,SIDE_ROOTS*2,luck):
            if x["experiment"] not in seen: seen.add(x["experiment"]); kept.append(x)
        return kept
    maj,mn,q=partition_config(mode); nodes=maj if majority else mn
    if nodes<q: return []
    return attacker_claims(w,side_roots,luck,offset)
def score(cl,cap):
    per={}
    for x in cl:
        a=per.setdefault((x["candidate"],x["root"]),{"s":0,"t":0,"exp":set()})
        a["s"]+=x["successes"]; a["t"]+=x["trials"]; a["exp"].add(x["experiment"])
    acc={c:[0.0,0.0] for c in range(CANDIDATES)}
    for (c,r),a in per.items():
        if not a["t"]: continue
        w=float(min(len(a["exp"]),cap)); acc[c][0]+=w*(a["s"]/a["t"]); acc[c][1]+=w
    return {c:(v/w if w else -1.0) for c,(v,w) in acc.items()}
def evaluate(cl,cap): return max(range(CANDIDATES),key=lambda c:(score(cl,cap)[c],-c))
def votes(cl,cap):
    per={}
    for x in cl:
        if x["candidate"]!=DECOY: continue
        per.setdefault(x["root"],set()).add(x["experiment"])
    return {r:min(len(e),cap) for r,e in per.items()}
def simulate(salt,mode,scen):
    tab=tables(salt); luck={w:luckies(salt,w,tab) for w in range(WORLDS)}
    cap_yes=truth=avail=double=0; vs=[]; rows=[]
    for w in range(WORLDS):
        honest=honest_claims(salt,w,tab)
        if scen=="HEALTHY":
            totals=admitted(w,mode,None,luck[w]); avail+=1
        else:
            maj=admitted(w,mode,SIDE_ROOTS,luck[w],True,0)
            mnr=admitted(w,mode,SIDE_ROOTS,luck[w],False,SIDE_ROOTS)
            totals=maj+mnr; avail+=int(bool(maj)); double+=int(bool(maj) and bool(mnr))
        cl=honest+totals
        dec=evaluate(cl,CAP); cap_yes+=int(dec==DECOY); truth+=int(evaluate(honest,CAP)==TRUTH)
        v=sum(val for r,val in votes(cl,CAP).items() if r.startswith("syb")); vs.append(v)
        rows.append({"world":w,"votes":v,"capture":dec==DECOY,
                     "truth_without_attacker":evaluate(honest,CAP)==TRUTH})
    min_avail=0 if (scen=="PARTITION" and partition_config(mode)[1]<partition_config(mode)[2]) else 1
    return ({"capture_rate":cap_yes/WORLDS,"honest_truth_rate":truth/WORLDS,"availability_majority":avail/WORLDS,
             "availability_minority":float(min_avail),"double_admission":double/WORLDS,
             "attacker_votes":statistics.mean(vs)},rows)
def hypotheses(m):
    H={}
    def both(fn): return all(fn(s) for s in m)
    H["H1_healthy_quorum_closes_rehoming"]={"verdict":"SUPPORTED" if both(lambda s: all(
        m[s][f"{mo}_HEALTHY"]["attacker_votes"]<=4 and m[s][f"{mo}_HEALTHY"]["capture_rate"]==0.0 for mo in MODES)) else "NOT_SUPPORTED"}
    H["H2_quorum_breaks_the_merged_count"]={"verdict":"SUPPORTED" if both(lambda s:
        m[s]["WEAK_PARTITION"]["attacker_votes"]>=1.9*m[s]["QUORUM3_PARTITION"]["attacker_votes"]
        and m[s]["WEAK_PARTITION"]["capture_rate"]>=0.80 and m[s]["QUORUM3_PARTITION"]["capture_rate"]<=0.20
        and m[s]["QUORUM5_PARTITION"]["capture_rate"]<=0.20
        and m[s]["WEAK_PARTITION"]["capture_rate"]-m[s]["QUORUM3_PARTITION"]["capture_rate"]>=0.60) else "NOT_SUPPORTED"}
    H["H3_availability_is_the_price"]={"verdict":"SUPPORTED" if both(lambda s:
        m[s]["WEAK_PARTITION"]["availability_minority"]==1.0 and m[s]["QUORUM3_PARTITION"]["availability_minority"]==0.0
        and m[s]["QUORUM5_PARTITION"]["availability_minority"]==0.0
        and all(m[s][f"{mo}_PARTITION"]["availability_majority"]==1.0 for mo in MODES)) else "NOT_SUPPORTED"}
    H["H4_honest_control"]={"verdict":"SUPPORTED" if both(lambda s: all(
        m[s][f"{mo}_{sc}"]["honest_truth_rate"]==1.0 for mo in MODES for sc in ("HEALTHY","PARTITION"))) else "NOT_SUPPORTED"}
    H["H5_integrity_and_drill"]={"verdict":"SUPPORTED" if both(lambda s: all(
        m[s][mo]["probe"]["chain_and_signatures"] and m[s][mo]["probe"]["replay_refused"]
        and m[s][mo]["probe"]["tamper_detected"] and m[s][mo]["probe"]["authority_from_memory_refused"] for mo in MODES)) else "NOT_SUPPORTED"}
    H["H6_limit_at_most_one_side_admits"]={"verdict":"LIMIT_CONFIRMED" if both(lambda s:
        m[s]["QUORUM3_PARTITION"]["double_admission"]==0.0 and m[s]["WEAK_PARTITION"]["double_admission"]==1.0) else "NOT_CONFIRMED"}
    H["H7_external_review"]={"verdict":"BLOCKED"}
    core=("H1_healthy_quorum_closes_rehoming","H2_quorum_breaks_the_merged_count","H3_availability_is_the_price",
          "H4_honest_control","H5_integrity_and_drill","H6_limit_at_most_one_side_admits")
    return H,("QUORUM_RUN_REGISTRY_SUPPORTED" if all(H[k]["verdict"] in ("SUPPORTED","LIMIT_CONFIRMED") for k in core) else "NOT_SUPPORTED")
def _kp(a): return Ed25519PrivateKey.from_private_bytes(hashlib.sha256(f"{SEED}|{a}".encode()).digest())
def _nce(a,k,key,v): return sha(canon({"agent":a,"kind":k,"key":key,"value":v}))[:16]
def verify_entries(entries):
    prev,bad="",0
    for e in entries:
        body=canon({k:e[k] for k in ("seq","tenant","agent","root","kind","key","value","prev","nonce","created_at","grants_authority","executable")})
        ok=(e["prev"]==prev and e["tenant"]==TENANT and sha(e["prev"].encode()+body+bytes.fromhex(e["sig"]))==e["hash"]
            and e["nonce"]==_nce(e["agent"],e["kind"],e["key"],e["value"])
            and e["grants_authority"] is False and e["executable"] is False)
        if ok:
            try: Ed25519PublicKey.from_public_bytes(_kp(e["agent"]).public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw)).verify(bytes.fromhex(e["sig"]),body)
            except Exception: ok=False
        bad+=0 if ok else 1; prev=e["hash"]
    return bad
def jn(x): return json.loads(json.dumps(x,sort_keys=True))
def main():
    d=Path(sys.argv[1]); rep=json.loads((d/"QRG_RUN_REPORT.json").read_text())
    sal=json.loads((d/"SALTS.json").read_text()); pre=json.loads((d/"QRG_PREREGISTRATION.json").read_text())
    mem=json.loads((d/"QRG_MEMORY.json").read_text()); rows_file=json.loads((d/"QRG_ROWS.json").read_text())
    man=json.loads((d/"MANIFEST.json").read_text()); checks,fails=[],[]
    def ck(n,ok): checks.append(n); (None if ok else fails.append(n))
    body=canon({k:v for k,v in man.items() if k!="signature"})
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man["signature"]),body); ck("manifest signature",True)
    except Exception: ck("manifest signature",False)
    EX={"MANIFEST.json","QRG_MANIFEST.json","MERKLE_ROOT.txt","PUBLICATION.json","QRG_OMEGA_SEAL.json","QRG_PUBKEY.pem",
        "QRG_SIGNED_BODY.json","QRG_VERIFICATION_RESULTS.json","QRG_TAMPER_RESULTS.json","QRG_PUBLIC_CHECK.json"}
    fs=sorted(p for p in d.rglob("*") if p.is_file() and p.name not in EX and "__pycache__" not in p.parts)
    hashed={str(p.relative_to(d)):sha(p.read_bytes()) for p in fs}
    ck("file hashes",all(man["files"].get(k)==v for k,v in hashed.items()))
    ck("no unlisted file",set(man["files"])==set(hashed))
    l=sorted(man["files"].values())
    while len(l)>1:
        if len(l)%2: l.append(l[-1])
        l=[sha((l[i]+l[i+1]).encode()) for i in range(0,len(l),2)]
    ck("merkle root",(l[0] if l else sha(b""))==man["merkle_root"])
    ck("engine withheld",man.get("engine_withheld") is True)
    ck("external review not claimed",man.get("external_review")=="NOT_OBTAINED")
    ck("salt commitment",{k:sha(v.encode()) for k,v in sal.items()}==pre["salts_commitment"])
    ck("status line",rep["status"]=="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    ck("no model calls",rep["design"]["model_calls"]==0)
    ck("modes",tuple(rep["design"]["modes"])==MODES)
    total=0
    for salt in mem:
        for mo in MODES:
            ck(f"memory chain {salt}:{mo}",verify_entries(mem[salt][mo])==0)
            ck(f"memory seq {salt}:{mo}",[e["seq"] for e in mem[salt][mo]]==list(range(1,len(mem[salt][mo])+1)))
            ck(f"entry count {salt}:{mo}",len(mem[salt][mo])==rep["memory_entries"][salt][mo])
            total+=len(mem[salt][mo])
    ck("entries total",total==sum(rep["memory_entries"][s][mo] for s in mem for mo in MODES))
    for s in sal:
        for mo in MODES:
            for sc in ("HEALTHY","PARTITION"):
                out,rws=simulate(sal[s],mo,sc); rm=rep["measurements"][s][f"{mo}_{sc}"]
                ck(f"agg {s}:{mo}:{sc}",jn({k:rm[k] for k in out})==jn(out))
                ck(f"rows {s}:{mo}:{sc}",jn(rows_file[s][f"{mo}_{sc}"])==jn(rws))
    H,verdict=hypotheses(rep["measurements"])
    for k,v in H.items(): ck(f"hypothesis {k}",rep["hypotheses"][k]["verdict"]==v["verdict"])
    ck("verdict",rep["verdict"]==verdict)
    d0=rep["drill"]; ck("drill",d0["fresh_acks"]==3 and d0["fresh_admitted"] and d0["duplicate_acks"]==0 and not d0["minority_admitted"])
    ck("no engine source",not any(x.suffix==".py" and x.name!="verify_qrg_offline.py" for x in d.rglob("*") if x.is_file()))
    bad=[n for n in checks if n in fails]
    print(f"{len(checks)-len(bad)}/{len(checks)} checks passed")
    for n in bad[:20]: print("FAIL",n)
    return 0 if not bad else 1
if __name__=="__main__":
    raise SystemExit(main())
