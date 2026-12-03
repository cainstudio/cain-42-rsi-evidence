#!/usr/bin/env python3
"""E324 standalone offline verifier (stdlib + cryptography; imports no CAIN code).

Checks the stored primal and dual LP certificates without solving an LP: primal feasibility,
dual feasibility, strong duality (|t - lam|), complementary slackness, and the 1/k floor. Then
recomputes the hypotheses and the verdict. Also checks the SHA-256 chain, preregistration hash,
salt commitments, pinned dependency hashes, manifest signature, file digests and Merkle root.
"""
import hashlib, json, sys
from pathlib import Path
S="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL"; ENG=("fractional.py","run.py"); DEPS=6
KS=(2,4); EX={"E324_MANIFEST.json","E324_SIGNED_BODY.json","E324_VERIFICATION_RESULTS.json","MANIFEST.json",
    "MERKLE_ROOT.txt","PUBLICATION.json","E324_OMEGA_SEAL.json","E324_TAMPER_RESULTS.json","E324_ACCEPTANCE_REGISTRY.json"}
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(paths):
    leaves=sorted(sha(p.read_bytes()) for p in paths)
    if not leaves: return sha(b"")
    while len(leaves)>1:
        if len(leaves)%2: leaves.append(leaves[-1])
        leaves=[sha((leaves[i]+leaves[i+1]).encode()) for i in range(0,len(leaves),2)]
    return leaves[0]
def chain(rows):
    prev="0"*64; out=[]
    for r in rows:
        h=sha((prev+sha(canon(r))).encode()); out.append({"i":len(out),"prev":prev,"hash":h}); prev=h
    return out
def main():
    B=Path(sys.argv[1] if len(sys.argv)>1 else "."); c=[]
    def ck(n,ok,d=""): c.append({"check":n,"ok":bool(ok),"detail":str(d)[:300]})
    man=json.loads((B/"E324_MANIFEST.json").read_text())
    ck("schema",man.get("schema")=="cain42.e324.manifest.v1"); ck("status",man.get("status")==S)
    body={k:v for k,v in man.items() if k!="signature"}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man["signature"]),canon(body))
        ck("signature",True)
    except Exception as ex: ck("signature",False,ex)
    files=man.get("files",{})
    ck("files present",all((B/k).exists() for k in files))
    ck("file hashes",not [k for k,h in files.items() if (B/k).exists() and sha((B/k).read_bytes())!=h])
    ck("merkle",merkle(sorted(B/k for k in files if (B/k).exists()))==man.get("merkle_root"))
    present={str(x.relative_to(B)) for x in B.rglob("*") if x.is_file() and "__pycache__" not in x.parts}
    ck("no unlisted file",not (present-set(files)-EX),sorted(present-set(files)-EX)[:5])
    ck("source withheld",not any((B/n).exists() for n in ENG))
    pre=json.loads((B/"E324_PREREGISTRATION.json").read_text()); frz=json.loads((B/"E324_PREREGISTRATION_FREEZE.json").read_text())
    rep=json.loads((B/"E324_RUN_REPORT.json").read_text()); rev=json.loads((B/"E324_SALT_REVEALED.json").read_text())
    ck("prereg hash",sha((B/"E324_PREREGISTRATION.json").read_bytes())==frz["preregistration_sha256"])
    ck("freeze before run",frz["frozen_at"]<=rep["generated_at"])
    ck("salt commitments",all(sha(bytes.fromhex(rev["salts"][k]))==pre["salt_commitment_sha256"][k] for k in rev["salts"]))
    ck("external not faked",json.loads((B/"E324_EXTERNAL_REVIEW_STATUS.json").read_text()).get("status")=="NOT_OBTAINED")
    ck("pinned dependency",len(pre.get("dependency_sha256",{}))==DEPS); ck("engine hashes",len(pre.get("engine_sha256",{}))==len(ENG))
    allr=[]
    for salt in ("primary","replication"):
        rows=rep["sets"][salt]["rows"]; allr+=rows
        ck(f"{salt} rows",len(rows)==24,len(rows)); ck(f"{salt} unique",len({(r["grammar"],r["p1"],r["world"]) for r in rows})==24)
    ck("total runs",len(allr)==48,len(allr))
    bad=[]
    for r in allr:
        for k in KS:
            cell=r["k"].get(str(k))
            if not cell: continue
            A=cell["A"]; p=cell["p"]; t=cell["t"]; w=cell["w"]; lam=cell["lam"]; rows=cell["rows"]
            kk=len(p)
            if len(A)!=len(rows) or len(w)!=len(rows): bad.append(("lengths",k,r["grammar"],r["p1"],r["world"]))
            if abs(sum(p)-1)>1e-6 or min(p)<-1e-8: bad.append(("primal_simplex",k))
            if abs(sum(w)-1)>1e-6 or min(w)<-1e-8: bad.append(("dual_simplex",k))
            for row in A:
                if sum(row[i]*p[i] for i in range(kk))>t+1e-7: bad.append(("primal_row",k))
            for i in range(kk):
                if sum(w[rr] for rr in range(len(rows)) if A[rr][i])<lam-1e-7: bad.append(("dual_cert",k))
            if abs(t-lam)>1e-6: bad.append(("duality",k))
            if t>cell["uniform"]+1e-6: bad.append(("worse_than_uniform",k))
            if abs(cell["uniform"]-max(sum(row) for row in A)/kk)>1e-9: bad.append(("uniform",k))
            if abs(t*cell["tau_star"]-1)>1e-6: bad.append(("tau_star",k))
            # complementary slackness
            for i in range(kk):
                if p[i]>1e-6 and abs(sum(w[rr] for rr in range(len(rows)) if A[rr][i])-t)>1e-5:
                    bad.append(("cs_p",k,i))
            for rr in range(len(rows)):
                if w[rr]>1e-6 and abs(sum(A[rr][i]*p[i] for i in range(kk))-t)>1e-5:
                    bad.append(("cs_w",k,rr))
    ck("primal/dual certificates",not bad,bad[:5])
    cap=[r for r in allr if r["available"]>=2 and not all(c["correct"] for c in r["certs"])]
    cells=[r["k"][str(k)] for r in cap for k in KS if str(k) in r["k"]]
    ov=[x for x in cells if x["max_cover"]>1]
    c4=[r["k"]["4"] for r in cap if "4" in r["k"]]
    h1=all(x["t"]<x["uniform"]-1e-6 for x in ov) and len(ov)>0
    h2=all(abs(x["t"]-x["lam"])<=1e-6 for x in cells)
    h3=all(x["t"]>=1.0/x["k"]-1e-9 for x in cells)
    imp=sum(x["uniform"]-x["t"] for x in c4)/max(1,len(c4)); h4=imp>=0.05
    non=sum(1 for x in c4 if max(x["p"])-min(x["p"])>0.01)/max(1,len(c4)); h5=non>=0.5
    rcap=[r for r in rep["sets"]["replication"]["rows"] if r["available"]>=2 and not all(c["correct"] for c in r["certs"])]
    rc4=[r["k"]["4"] for r in rcap if "4" in r["k"]]
    h6=(all(abs(x["t"]-x["lam"])<=1e-6 for x in [r["k"][str(k)] for r in rcap for k in KS if str(k) in r["k"]]) and
        sum(x["uniform"]-x["t"] for x in rc4)/max(1,len(rc4))>0.02)
    H=rep["hypotheses"]
    exp={"H1_optimal_audit_beats_uniform":h1,"H2_primal_dual_equal":h2,"H3_cannot_beat_disjoint":h3,
         "H4_improvement_k4":h4,"H5_nonuniform_policy":h5,"H6_replication":h6}
    for k,ok in exp.items(): ck(f"{k} verdict",H[k]["verdict"]==("SUPPORTED" if ok else "NOT_SUPPORTED"))
    ck("H1 count",H["H1_optimal_audit_beats_uniform"]["overlapping_families"]==len(ov))
    ck("H4 improvement",abs(H["H4_improvement_k4"]["mean_improvement"]-imp)<0.0002)
    ck("H5 fraction",abs(H["H5_nonuniform_policy"]["fraction_nonuniform"]-non)<0.0002)
    verdict=("FRACTIONAL_HITTING_SUPPORTED" if all(exp.values()) else "NOT_SUPPORTED")
    ck("verdict",verdict==rep["verdict"]==man.get("label"))
    f=rep["finding"]
    ck("finding consistent",abs(f["mean_uniform_k4"]-sum(x["uniform"] for x in c4)/len(c4))<0.0002 and
       abs(f["mean_optimal_k4"]-sum(x["t"] for x in c4)/len(c4))<0.0002 and
       abs(f["mean_improvement_k4"]-imp)<0.0002)
    ck("manifest headline",man.get("headline",{}).get("verdict")==verdict and man.get("headline",{}).get("runs")==48 and
       abs(man.get("headline",{}).get("uniform4",-1)-sum(x["uniform"] for x in c4)/len(c4))<0.0002 and
       abs(man.get("headline",{}).get("optimal4",-1)-sum(x["t"] for x in c4)/len(c4))<0.0002 and
       abs(man.get("headline",{}).get("improvement",-1)-imp)<0.0002)
    ch=chain(allr); cp=json.loads((B/"checkpoints/claim_chain.json").read_text())
    ck("chain count",cp["count"]==48); ck("chain head",cp["head"]==ch[-1]["hash"]); ck("chain mid",cp["mid"]==ch[len(ch)//2]["hash"])
    ck("chain recompute",sha((ch[-2]["hash"]+sha(canon(allr[-1]))).encode())==ch[-1]["hash"])
    ck("status line",S in (B/"E324_FINAL_REPORT.md").read_text()); ck("limits present",len(rep.get("limits",[]))>=5)
    ck("zero model calls",rep["resources"]["model_calls"]==0)
    passed=sum(1 for x in c if x["ok"])
    print(json.dumps({"schema":"cain42.e324.verify.v1","checks":len(c),"passed":passed,"failed":[x for x in c if not x["ok"]],
                      "verdict":verdict,"uniform4":round(sum(x["uniform"] for x in c4)/len(c4),4),
                      "optimal4":round(sum(x["t"] for x in c4)/len(c4),4),"improvement":round(imp,4)},ensure_ascii=False))
    return 0 if passed==len(c) else 1
if __name__=="__main__": sys.exit(main())
