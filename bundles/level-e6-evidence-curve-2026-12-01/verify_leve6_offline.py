#!/usr/bin/env python3
import hashlib, json, statistics, sys
from pathlib import Path
FAIL=[]
def ck(n,c,d=""):
    print(("PASS " if c else "FAIL ")+n+((" :: "+str(d)) if d and not c else ""))
    if not c: FAIL.append(n)
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(hs):
    lv=sorted(hs)
    while len(lv)>1:
        if len(lv)%2: lv.append(lv[-1])
        lv=[sha((lv[i]+lv[i+1]).encode()) for i in range(0,len(lv),2)]
    return lv[0] if lv else sha(b"")
def main():
    b=Path(sys.argv[1] if len(sys.argv)>1 else ".")
    r=json.loads((b/"LEVEL_E6_REPORT.json").read_text()); pre=json.loads((b/"LEVEL_E6_PREREGISTRATION.json").read_text())
    man=json.loads((b/"MANIFEST.json").read_text())
    ck("sealed",r.get("sealed") is True); ck("status",r.get("status")=="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    ck("zero model calls",r.get("model_calls")==0)
    body={k:v for k,v in pre.items() if k!="prereg_sha256"}; ck("prereg",sha(canon(body))==pre["prereg_sha256"])
    S=r["design"]["salts"]; T=r["design"]["thetas"]; BUD=r["design"]["budgets"]
    gaps={}
    for x in S:
        for B in BUD:
            for fam in ("H1","H2"):
                cell=r["salts"][x][str(B)]["held"][fam]; rows=cell["rows"]
                ch=statistics.mean(p["chosen"] for p in rows)
                orc={str(t): statistics.mean(p["oracle"][str(t)] for p in rows) for t in T}
                best=max(orc.values())
                ck(f"{x} {B} {fam} chosen",abs(ch-cell["chosen"])<=1e-9,(ch,cell["chosen"]))
                ck(f"{x} {B} {fam} oracle",abs(best-cell["oracle"])<=1e-9,(best,cell["oracle"]))
                gaps[(x,B,fam)]=best-ch
    def imp(x,B,f):
        c=r["salts"][x][str(B)]["held"][f]; return c["chosen"]-c["base"]
    hy=r["hypotheses"]; SES=r["design"]["sesoi"]
    e={"H1_underidentified_at_60":all(gaps[(x,60,"H1")]>=SES for x in S),
       "H2_identified_at_240":all(gaps[(x,240,"H1")]<=0.05 for x in S),
       "H3_budget_closes_gap":all(imp(x,240,"H1")-imp(x,60,"H1")>=SES for x in S),
       "H4_shifted_family":all(gaps[(x,60,"H2")]>=SES and gaps[(x,240,"H2")]<=0.05 and imp(x,240,"H2")-imp(x,60,"H2")>=SES for x in S)}
    e["H5_replicated"]=e["H1_underidentified_at_60"] and e["H2_identified_at_240"] and e["H3_budget_closes_gap"]
    for k,v in e.items(): ck(k,hy[k]["supported"]==v,(hy[k]["supported"],v))
    ok=sum(e.values()); prim=e["H2_identified_at_240"] and e["H3_budget_closes_gap"]
    ver="EVIDENCE_BUDGET_CLOSES_GAP" if (prim and e["H1_underidentified_at_60"]) else "NOT_SUPPORTED"
    ck("count",r["hypotheses_supported"]==ok); ck("verdict",r["verdict"]==ver,(r["verdict"],ver))
    d=man["files"]; act=[p for p in b.rglob("*") if p.is_file() and p.name not in ("MANIFEST.json","MERKLE_ROOT.txt","VERIFICATION_RESULTS.json","TAMPER_RESULTS.json")]
    ck("files",sorted(str(p.relative_to(b)) for p in act)==sorted(d))
    ck("merkle",merkle([sha((b/x).read_bytes()) for x in d])==man["merkle_root"])
    ck("merkle file",(b/"MERKLE_ROOT.txt").read_text().strip()==man["merkle_root"])
    ck("hashes",all(sha((b/x).read_bytes())==h for x,h in d.items()))
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    bm={k:v for k,v in man.items() if k!="signature"}
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man["signature"]),canon(bm)); ck("sig",True)
    except Exception as ex: ck("sig",False,ex)
    print(); print("FAILED "+str(len(FAIL)) if FAIL else "ALL CHECKS PASSED"); return 1 if FAIL else 0
if __name__=="__main__": raise SystemExit(main())
