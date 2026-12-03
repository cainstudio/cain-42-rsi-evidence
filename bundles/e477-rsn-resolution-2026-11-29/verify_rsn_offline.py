#!/usr/bin/env python3
import json, sys, hashlib, statistics as st
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":")).encode()
def sha(b): return hashlib.sha256(b).hexdigest()
D=Path(__file__).resolve().parent
man=json.loads((D/"MANIFEST.json").read_text()); rep=json.loads((D/"RSN_RUN_REPORT.json").read_text())
pre=json.loads((D/"RSN_PREREGISTRATION.json").read_text())
f=[]
def ck(n,ok,d=""):
    print(("PASS " if ok else "FAIL ")+n+(" "+d if d else ""));  None if ok else f.append(n)
b={k:v for k,v in man.items() if k!="signature"}
Ed25519PublicKey.from_public_bytes(bytes.fromhex(man["public_key"])).verify(bytes.fromhex(man["signature"]),canon(b)); ck("manifest_signature",True)
for fn,want in man["files"].items(): ck("file:"+fn, sha((D/fn).read_bytes())==want)
ck("merkle_file",(D/"MERKLE_ROOT.txt").read_text().strip()==man["merkle_root"])
for i,c in enumerate(pre["design"]["salts_commit"]): ck(f"salt_commit_{i}", sha(bytes.fromhex(rep["salts_revealed"][i]))==c)
def corr(xs,ys):
    mx,my=st.mean(xs),st.mean(ys); num=sum((x-mx)*(y-my) for x,y in zip(xs,ys))
    dx=sum((x-mx)**2 for x in xs)**.5; dy=sum((y-my)**2 for y in ys)**.5
    return num/(dx*dy) if dx and dy else 0.0
for key,res in rep["results"].items():
    for R in map(str,rep["R"]):
        xs=[];ys=[];fp=0;reg=[]
        for blk in res["blocks"]:
            d=blk["R"][R]
            for row in d["rows"]: xs.append(row["prot"]); ys.append(row["fin"])
            fp+=d["false_promote"]; reg.append(d["regret"])
        ck(f"{key}:R{R}:r", abs(corr(xs,ys)-res["by_R"][R]["r"])<1e-6)
        ck(f"{key}:R{R}:fp", abs(fp/rep["reps"]-res["by_R"][R]["false_promote"])<1e-9)
        ck(f"{key}:R{R}:regret", abs(st.mean(reg)-res["by_R"][R]["regret"])<1e-6)
h=rep["hypotheses"]; s=[h["salt1"],h["salt2"]]
chk={k: bool(s[0][k] and s[1][k]) for k in ("H2_r_increases","H3_fp_halves","H4_regret_falls","H6_sign_agrees")}
ck("checks", chk==rep["checks"])
v="SUPPORTED" if all(chk.values()) else ("PARTIAL" if sum(chk.values())>=2 else "NOT_SUPPORTED")
ck("verdict", v==rep["verdict"], v)
ck("status", rep["status"]=="AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL")
print(f"\n{'OK' if not f else 'FAILED'}: {len(f)} failure(s)"); sys.exit(0 if not f else 1)
