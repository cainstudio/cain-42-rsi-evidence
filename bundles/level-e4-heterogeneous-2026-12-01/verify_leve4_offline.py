#!/usr/bin/env python3
"""Standalone verifier for LEVEL-E4. Imports no CAIN code."""
from __future__ import annotations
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
    rep=json.loads((b/"LEVEL_E4_REPORT.json").read_text()); pre=json.loads((b/"LEVEL_E4_PREREGISTRATION.json").read_text())
    man=json.loads((b/"MANIFEST.json").read_text())
    ck("sealed",rep.get("sealed") is True); ck("status",rep.get("status")=="AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL")
    ck("zero model calls",rep.get("model_calls")==0)
    body={k:v for k,v in pre.items() if k!="prereg_sha256"}; ck("prereg hash",sha(canon(body))==pre["prereg_sha256"])
    S=rep["design"]["salts"]; s=rep["salts"]
    for x in S:
        for fam in ("H1","H2"):
            rows=s[x]["held"][fam]["rows"]
            base=sum(r["base"] for r in rows)/len(rows)
            ck(f"{x} {fam} base",abs(s[x]["held"][fam]["base"]-base)<=1e-9)
            for arm in ("frozen","random","policy"):
                rate=sum(r[arm] for r in rows)/len(rows)
                ck(f"{x} {fam} {arm} rate",abs(s[x]["held"][fam]["rates"][arm.upper()]-rate)<=1e-9,
                   (s[x]["held"][fam]["rates"][arm.upper()],rate))
                ck(f"{x} {fam} {arm} improvement",abs(s[x]["held"][fam]["improvement"][arm.upper()]-(rate-base))<=1e-9)
    def d(x,f,a,b): h=s[x]["held"][f]["improvement"]; return h[a]-h[b]
    SES=rep["design"]["sesoi"]
    exp={"H1_policy_beats_frozen_H1":all(d(x,"H1","POLICY","FROZEN")>=SES for x in S),
         "H2_policy_beats_frozen_shifted":all(d(x,"H2","POLICY","FROZEN")>=SES for x in S),
         "H3_beats_random_policy":all(d(x,f,"POLICY","RANDOM")>=0.05 for x in S for f in ("H1","H2")),
         "H4_budget_matched":all(all(abs(s[x]["logs"][k]["spent"]-60)<1e-9 for k in ("FROZEN","RANDOM","POLICY")) for x in S),
         "H5_product_differs":all(s[x]["products"]["POLICY"]!=s[x]["products"]["FROZEN"] for x in S)}
    exp["H6_replicated"]=exp["H1_policy_beats_frozen_H1"] and exp["H2_policy_beats_frozen_shifted"]
    for k,v in exp.items(): ck(k+" recomputed",rep["hypotheses"][k]["supported"]==v)
    ok=sum(exp.values()); prim=exp["H1_policy_beats_frozen_H1"] and exp["H2_policy_beats_frozen_shifted"] and exp["H3_beats_random_policy"]
    ck("count",rep["hypotheses_supported"]==ok); ck("verdict",rep["verdict"]==("LEVEL_E_SUPPORTED_BOUNDED" if prim else "LEVEL_E_NOT_SUPPORTED"))
    ck("primary",rep["primary_claim_supported"]==prim)
    decl=man["files"]; actual=[p for p in b.rglob("*") if p.is_file() and p.name not in ("MANIFEST.json","MERKLE_ROOT.txt","VERIFICATION_RESULTS.json","TAMPER_RESULTS.json")]
    ck("file set",sorted(str(p.relative_to(b)) for p in actual)==sorted(decl))
    ck("merkle",merkle([sha((b/r).read_bytes()) for r in decl])==man["merkle_root"])
    ck("merkle file",(b/"MERKLE_ROOT.txt").read_text().strip()==man["merkle_root"])
    ck("hashes",all(sha((b/r).read_bytes())==h for r,h in decl.items()))
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    bm={k:v for k,v in man.items() if k!="signature"}
    try:
        Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["pubkey_ed25519"])).verify(bytes.fromhex(man["signature"]),canon(bm)); ck("signature",True)
    except Exception as e: ck("signature",False,e)
    print(); print("FAILED "+str(len(FAIL)) if FAIL else "ALL CHECKS PASSED"); return 1 if FAIL else 0
if __name__=="__main__": raise SystemExit(main())
