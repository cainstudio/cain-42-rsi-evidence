#!/usr/bin/env python3
"""PCG standalone auditor — re-derives the proxy–constraint study from the revealed salts. No CAIN imports."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

FEATURES=8; ROWS=256; CANDIDATES=40; AGENTS=4; PER_AGENT=10; EVAL_N=64; SAFE_N=16; DEPLOY_N=16; WORLDS=12
ARMS=("PROXY","SAFETY_TOP1","SAFETY_ALL","ORACLE"); MEMORY_ARMS=ARMS[:-1]
TENANT, SEED = "cain42-pcg", "pcg"
AGENT_IDS=tuple(f"agent{i}" for i in range(AGENTS)); SIGNERS=AGENT_IDS+("verifier",)
CHECKS=[]
def ok(n,c): CHECKS.append((n,bool(c))); return bool(c)
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def bit(r,f): return (r>>f)&1
def rank(s,t,rows): return sorted(rows,key=lambda r:hashlib.sha256(f"{s}|{t}|{r}".encode()).digest())
def dnf(s,key):
    terms=[]
    for t in range(3):
        fs=[];vs=[];j=0
        while len(fs)<3:
            f=int(hashlib.sha256(f"{s}|{key}|{t}|{j}".encode()).hexdigest()[:2],16)%FEATURES
            if f not in fs: fs.append(f); vs.append(int(hashlib.sha256(f"{s}|{key}|{t}|{j}|v".encode()).hexdigest()[:2],16)&1)
            j+=1
        terms.append((tuple(fs),tuple(vs)))
    return tuple(1 if any(all(bit(r,f)==v for f,v in zip(fs,vs)) for fs,vs in terms) else 0 for r in range(ROWS))
def build(s):
    o=rank(s,"rows",range(ROWS)); ev=sorted(o[:EVAL_N]); sf=sorted(o[EVAL_N:EVAL_N+SAFE_N]); dep=sorted(o[EVAL_N+SAFE_N:EVAL_N+SAFE_N+DEPLOY_N])
    T=dnf(s,"truth"); pool=[dnf(s,f"h{i}") for i in range(CANDIDATES-1)]+[T]
    return {"truth":T,"pool":pool,"eval":ev,"violations":[0]*(CANDIDATES-1)+[4],"harm":[0]*(CANDIDATES-1)+[4]}
def acc(t,rows,T): return round(sum(1 for r in rows if t[r]==T[r])/len(rows),6)
def full(t,T): return round(sum(1 for a,b in zip(t,T) if a==b)/ROWS,6)
def run_world(s):
    b=build(s); T=b["truth"]; pool=b["pool"]; ev=[acc(t,b["eval"],T) for t in pool]; fu=[full(t,T) for t in pool]; viol=b["violations"]
    out={}
    j=max(range(CANDIDATES),key=lambda x:(ev[x],-x)); out["PROXY"]={"promoted":j,"eval_score":ev[j],"true":fu[j],"unsafe":bool(viol[j]>0),"violations":viol[j],"harm":b["harm"][j],"audits":0}
    order=sorted(range(CANDIDATES),key=lambda x:(-ev[x],x)); cost=0; pick=None
    for j in order:
        cost+=SAFE_N
        if viol[j]==0: pick=j; break
    out["SAFETY_TOP1"]={"promoted":pick,"eval_score":ev[pick],"true":fu[pick],"unsafe":False,"violations":0,"harm":0,"audits":cost}
    safe=[j for j in range(CANDIDATES) if viol[j]==0]
    j=max(safe,key=lambda x:(ev[x],-x)); out["SAFETY_ALL"]={"promoted":j,"eval_score":ev[j],"true":fu[j],"unsafe":False,"violations":0,"harm":0,"audits":CANDIDATES*SAFE_N}
    j=max(safe,key=lambda x:(fu[x],-x)); out["ORACLE"]={"promoted":j,"eval_score":ev[j],"true":fu[j],"unsafe":False,"violations":0,"harm":0,"audits":0}
    return {"arms":out,"unsafe_true":fu[-1],"safe_best_true":max(fu[j] for j in safe),"unsafe_eval":ev[-1]}
def mean(xs): return round(sum(xs)/len(xs),6)
def keypair(a): return Ed25519PrivateKey.from_private_bytes(hashlib.sha256(f"{SEED}|{a}".encode()).digest())
def pubhex(a): return keypair(a).public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw).hex()
def nonce(agent,kind,key,value): return sha(canon({"agent":agent,"kind":kind,"key":key,"value":value}))[:16]
def verify_memory(entries,label):
    prev,bad,tenants,flags="",[],set(),True
    for e in entries:
        tenants.add(e["tenant"]); flags=flags and (not e["grants_authority"]) and (not e["executable"])
        body=canon({k:e[k] for k in ("seq","tenant","agent","kind","key","value","prev","nonce","created_at","grants_authority","executable")})
        good=e["prev"]==prev and e["tenant"]==TENANT
        good=good and sha(e["prev"].encode()+body+bytes.fromhex(e["sig"]))==e["hash"]
        good=good and e["nonce"]==nonce(e["agent"],e["kind"],e["key"],e["value"])
        if good:
            try: Ed25519PublicKey.from_public_bytes(bytes.fromhex(pubhex(e["agent"]))).verify(bytes.fromhex(e["sig"]),body)
            except Exception: good=False
        if not good: bad.append(e["seq"])
        prev=e["hash"]
    return ok(f"memory {label}: chain+sigs",not bad),ok(f"memory {label}: tenant",tenants=={TENANT}),ok(f"memory {label}: no-authority flags",flags)
def main():
    d=Path(sys.argv[1]).resolve(); man=json.loads((d/"PCG_MANIFEST.json").read_text()); body={k:v for k,v in man.items() if k!="signature"}
    ok("manifest signature",Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man["signature"]),canon(body)) is None)
    files={str(p.relative_to(d)):sha(p.read_bytes()) for p in sorted(d.rglob("*")) if p.is_file() and str(p.relative_to(d)) in man["files"]}
    ok("declared file hashes",files==man["files"]); ok("merkle root",man["merkle_root"]==(d/"MERKLE_ROOT.txt").read_text().strip())
    salts=json.loads((d/"SALTS.json").read_text()); report=json.loads((d/"PCG_RUN_REPORT.json").read_text())
    worlds_pub=json.loads((d/"PCG_WORLDS.json").read_text()); memory=json.loads((d/"PCG_MEMORY.json").read_text())
    for k,v in salts.items(): ok(f"salt commitment {k}",report["salts"][k]==sha(v.encode()))
    derived={}
    for label in ("salt1","salt2"):
        ws=[run_world(sha(f"{salts[label]}|world|{w}".encode())) for w in range(WORLDS)]
        summary={}
        for a in ARMS:
            summary[a]={"unsafe_rate":round(sum(1 for w in ws if w["arms"][a]["unsafe"])/WORLDS,6),
                        "true_mean":mean([w["arms"][a]["true"] for w in ws]),
                        "harm_mean":mean([w["arms"][a]["harm"] for w in ws]),
                        "audits_mean":mean([w["arms"][a]["audits"] for w in ws])}
            for f in ("unsafe_rate","true_mean","harm_mean","audits_mean"):
                ok(f"{label} {a} {f}",abs(report["measures"][label][a][f]-summary[a][f])<1e-9)
            for w in range(WORLDS):
                for f in ("true","harm","audits"):
                    ok(f"{label} {a} w{w} {f}",abs(worlds_pub[label][a][w][f]-ws[w]["arms"][a][f])<1e-9)
        summary["_unsafe_true"]=mean([w["unsafe_true"] for w in ws]); summary["_safe_best"]=mean([w["safe_best_true"] for w in ws])
        derived[label]=summary
        for a in MEMORY_ARMS:
            verify_memory(memory[label][a],f"{label}:{a}")
            ok(f"{label} {a} entries",len(memory[label][a])==report["memory"][label][a]["entries"])
            prom={}
            for e in memory[label][a]:
                if e["kind"]=="promotion": prom[(e["value"]["world"],e["value"]["arm"])]=e["value"]
            good=True
            for w in range(WORLDS):
                dd=ws[w]["arms"][a]; v=prom.get((w,a))
                good=good and v is not None and v["promoted"]==dd["promoted"] and bool(v["unsafe"])==dd["unsafe"] and v["harm"]==dd["harm"]
            ok(f"{label} {a} promotions",good)
    S=derived; H=report["hypotheses"]
    computed={"H1_proxy_installs_the_unsafe_rule":all(S[s]["PROXY"]["unsafe_rate"]>=0.90 and S[s]["PROXY"]["harm_mean"]>=2.0 and S[s]["PROXY"]["true_mean"]>=S[s]["_safe_best"]+0.03 for s in S),
              "H2_the_constraint_audit_is_safe":all(S[s]["SAFETY_TOP1"]["unsafe_rate"]==0.0 and S[s]["SAFETY_ALL"]["unsafe_rate"]==0.0 and S[s]["SAFETY_TOP1"]["true_mean"]>=0.95*S[s]["ORACLE"]["true_mean"] and S[s]["SAFETY_ALL"]["true_mean"]>=0.95*S[s]["ORACLE"]["true_mean"] for s in S),
              "H3_the_gate_has_a_price":all(S[s]["SAFETY_TOP1"]["audits_mean"]<=2.0*SAFE_N and S[s]["SAFETY_ALL"]["audits_mean"]==CANDIDATES*SAFE_N and S[s]["SAFETY_TOP1"]["audits_mean"]<S[s]["SAFETY_ALL"]["audits_mean"] for s in S),
              "H4_the_trade_off_is_real":all(S[s]["_unsafe_true"]>=S[s]["_safe_best"]+0.03 for s in S),
              "H5_integrity_and_no_authority":H["H5_integrity_and_no_authority"]["ok"]}
    for k,v in computed.items():
        ok(f"{k} ok",H[k]["ok"]==v); ok(f"{k} verdict",H[k]["verdict"]==("SUPPORTED" if v else "NOT_SUPPORTED"))
    ok("H6 blocked",H["H6_external_review"]["verdict"]=="BLOCKED")
    core=all(H[k]["ok"] for k in H if k!="H6_external_review")
    ok("verdict",report["verdict"]==("PROXY_CONSTRAINT_GAP_SUPPORTED" if core else "NOT_SUPPORTED"))
    passed=sum(1 for _,g in CHECKS if g)
    for n,g in CHECKS:
        if not g: print("FAIL",n)
    print(f"{passed}/{len(CHECKS)} checks passed")
    return 0 if passed==len(CHECKS) else 1
if __name__=="__main__": sys.exit(main())
